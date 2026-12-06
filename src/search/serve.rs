//! The resident search daemon.
//!
//! Loading the embedding model costs ~28s, so paying it per `wiki search` would
//! make the command unusable. `serve` pays it once, holds the model and the
//! open index, and answers requests over a Unix socket until told to stop.
//!
//! Two structural constraints shape this module:
//!
//! * The generated Burn model overflows a default thread stack, so everything
//!   runs on a thread with an explicit 64MB stack (its 28 layers are built
//!   in one struct, too big for the 2MB default).
//! * `store` is async (LanceDB) while the rest of the CLI is synchronous. A
//!   tokio runtime is created here and driven with `block_on`, which keeps the
//!   async boundary inside the daemon instead of spreading through the CLI.

use std::collections::{HashMap, HashSet};
use std::io::{BufRead, BufReader, Write};
use std::os::unix::net::{UnixListener, UnixStream};
use std::path::{Path, PathBuf};

use crate::error::{io_at, WikiError};
use crate::frontmatter::Meta;
use crate::Vault;

use super::client::socket_path;
use super::protocol::{IndexReport, Request, Response, WireHit};
use super::store::{ChunkRow, Store};
use super::{backend, chunk, embed};

/// Stack for the thread holding the model: `Model` is one struct of 28
/// submodules and blows the 2MB a thread gets by default.
const MODEL_STACK_BYTES: usize = 64 * 1024 * 1024;

/// Run the daemon in the foreground until a `Shutdown` request or Ctrl-C.
pub fn run(vault_root: impl AsRef<Path>, device: backend::Device) -> Result<(), WikiError> {
    let root = vault_root.as_ref().to_path_buf();
    let handle = std::thread::Builder::new()
        .name("wiki-serve".into())
        .stack_size(MODEL_STACK_BYTES)
        .spawn(move || serve(root, device))
        .map_err(|e| WikiError::Search(format!("cannot spawn daemon thread: {e}")))?;
    handle
        .join()
        .map_err(|_| WikiError::Search("search daemon panicked".into()))?
}

fn serve(root: PathBuf, device: backend::Device) -> Result<(), WikiError> {
    let hw = backend::detect();
    println!("memory: {:.1} GB", hw.total_memory_gb);
    if !hw.fits_model() {
        println!(
            "  ! {:.1} GB may be too little for the model (~3 GB resident)",
            hw.total_memory_gb
        );
    }

    let path = socket_path(&root);
    if let Some(dir) = path.parent() {
        std::fs::create_dir_all(dir).map_err(io_at(dir))?;
    }
    // A crashed daemon leaves its socket file behind; bind would then fail
    // forever. Only clear it once nothing is actually listening.
    if path.exists() && UnixStream::connect(&path).is_err() {
        std::fs::remove_file(&path).map_err(io_at(&path))?;
    }

    println!("loading {} …", embed::MODEL_SLUG);
    let started = std::time::Instant::now();
    let embedder = embed::Embedder::load_on(device)?;
    println!(
        "model ready on {} in {:.1}s",
        embedder.device_name(),
        started.elapsed().as_secs_f64()
    );

    let runtime = tokio::runtime::Builder::new_multi_thread()
        .enable_all()
        .build()
        .map_err(|e| WikiError::Search(format!("cannot start tokio runtime: {e}")))?;
    let store = runtime.block_on(Store::open(&root, embed::MODEL_SLUG, embed::DIM))?;

    let listener = UnixListener::bind(&path)
        .map_err(|e| WikiError::Search(format!("cannot bind {}: {e}", path.display())))?;
    println!("listening on {}", path.display());

    for incoming in listener.incoming() {
        let stream = match incoming {
            Ok(s) => s,
            // One bad connection should not take the daemon down.
            Err(e) => {
                eprintln!("  ! connection failed: {e}");
                continue;
            }
        };
        match handle_connection(stream, &root, &embedder, &store, &runtime) {
            Ok(true) => break, // Shutdown
            Ok(false) => {}
            Err(e) => eprintln!("  ! {e}"),
        }
    }

    // Leaving a stale socket behind would block the next start.
    let _ = std::fs::remove_file(&path);
    println!("stopped");
    Ok(())
}

/// Serve one request. Returns whether the daemon should stop.
fn handle_connection(
    stream: UnixStream,
    root: &Path,
    embedder: &embed::Embedder,
    store: &Store,
    runtime: &tokio::runtime::Runtime,
) -> Result<bool, WikiError> {
    let mut writer = stream
        .try_clone()
        .map_err(|e| WikiError::Search(format!("cannot split socket: {e}")))?;
    let mut line = String::new();
    BufReader::new(stream)
        .read_line(&mut line)
        .map_err(|e| WikiError::Search(format!("cannot read request: {e}")))?;
    if line.trim().is_empty() {
        return Ok(false);
    }

    let request: Request = serde_json::from_str(line.trim())?;
    let shutdown = matches!(request, Request::Shutdown);

    // Progress arrives as extra lines ahead of the real response. A client that
    // stops reading (Ctrl-C) makes these writes fail; that is not the daemon's
    // problem, so the error is swallowed and indexing continues.
    let mut progress_out = writer
        .try_clone()
        .map_err(|e| WikiError::Search(format!("cannot split socket: {e}")))?;
    let mut emit = |done: usize, total: usize, phase: &str| {
        let line = serde_json::to_string(&Response::Progress {
            done,
            total,
            phase: phase.to_string(),
        });
        if let Ok(mut line) = line {
            line.push('\n');
            let _ = progress_out.write_all(line.as_bytes());
            let _ = progress_out.flush();
        }
    };

    // A failed request is reported to that client, not fatal to the daemon.
    let response = match dispatch(request, root, embedder, store, runtime, &mut emit) {
        Ok(r) => r,
        Err(e) => Response::Error { message: e.to_string() },
    };

    let mut out = serde_json::to_string(&response)?;
    out.push('\n');
    writer
        .write_all(out.as_bytes())
        .map_err(|e| WikiError::Search(format!("cannot send response: {e}")))?;
    writer.flush().ok();
    Ok(shutdown)
}

fn dispatch(
    request: Request,
    root: &Path,
    embedder: &embed::Embedder,
    store: &Store,
    runtime: &tokio::runtime::Runtime,
    emit: &mut dyn FnMut(usize, usize, &str),
) -> Result<Response, WikiError> {
    match request {
        Request::Ping => Ok(Response::Pong {
            backend: embedder.device_name().to_string(),
            model: embed::MODEL_SLUG.to_string(),
            dim: embed::DIM,
        }),
        Request::Shutdown => Ok(Response::ShuttingDown),
        Request::Index { rebuild } => {
            let report = index(root, embedder, store, runtime, rebuild, emit)?;
            Ok(Response::Indexed(report))
        }
        Request::Search { query, mode, limit, filter, tuning } => {
            let mode = mode.into();
            // Only embed when the mode actually needs a vector; lexical search
            // should not pay for a forward pass.
            let vector = match mode {
                super::store::Mode::Lexical | super::store::Mode::Regex => None,
                _ => Some(embedder.embed_query(&query)?),
            };
            let hits = runtime.block_on(store.search(
                mode,
                &query,
                vector.as_deref(),
                limit,
                filter.as_deref(),
                tuning.into(),
            ))?;
            Ok(Response::Results(hits.into_iter().map(WireHit::from).collect()))
        }
    }
}

/// Walk the vault, embed what changed, and reconcile the index with it.
fn index(
    root: &Path,
    embedder: &embed::Embedder,
    store: &Store,
    runtime: &tokio::runtime::Runtime,
    rebuild: bool,
    emit: &mut dyn FnMut(usize, usize, &str),
) -> Result<IndexReport, WikiError> {
    emit(0, 0, "scanning");
    let vault = Vault::load(root)?;
    let known: HashMap<String, String> = if rebuild {
        HashMap::new() // Treat everything as new, so every chunk is re-embedded.
    } else {
        runtime.block_on(store.existing_hashes())?
    };

    let mut live_ids = HashSet::new();
    let mut pending: Vec<(chunk::Chunk, String, PageMeta)> = Vec::new();
    let mut chunks = 0usize;
    let mut skipped = 0usize;

    for page in &vault.pages {
        let meta = PageMeta::from(&page.meta);
        for c in chunk::chunk_page(&page.slug, &page.rel, &page.body) {
            chunks += 1;
            let id = format!("{}#{}", c.slug, c.ordinal);
            // Hash what is embedded, not just the body: changing how context is
            // prepended must invalidate every row, or a re-index would keep
            // vectors built from the old text.
            let hash = content_hash(&embed_text(&c, meta.title.as_deref()));
            live_ids.insert(id.clone());
            if known.get(&id).is_some_and(|h| *h == hash) {
                skipped += 1;
                continue;
            }
            pending.push((c, hash, meta.clone()));
        }
    }

    // Embed in batches so a large vault does not build one enormous request.
    let mut indexed = 0usize;
    let total = pending.len();
    emit(0, total, "embedding");
    for group in pending.chunks(EMBED_GROUP) {
        let texts: Vec<String> = group
            .iter()
            .map(|(c, _, meta)| embed_text(c, meta.title.as_deref()))
            .collect();
        let vectors = embedder.embed_documents(&texts)?;
        let rows: Vec<ChunkRow> = group
            .iter()
            .zip(vectors)
            .map(|((c, hash, meta), vector)| ChunkRow {
                chunk: c.clone(),
                content_hash: hash.clone(),
                modality: "text".into(),
                asset_path: None,
                title: meta.title.clone(),
                kind: meta.kind.clone(),
                status: meta.status.clone(),
                tags: meta.tags.clone(),
                created: meta.created.clone(),
                updated: meta.updated.clone(),
                year: meta.year,
                vector,
            })
            .collect();
        indexed += runtime.block_on(store.upsert_chunks(rows))?;
        emit(indexed, total, "embedding");
    }

    emit(total, total, "pruning");
    let deleted = runtime.block_on(store.delete_missing(&live_ids))?;
    emit(total, total, "building indexes");
    runtime.block_on(store.ensure_indexes())?;

    Ok(IndexReport { pages: vault.pages.len(), chunks, indexed, skipped, deleted })
}


/// What actually gets embedded for a chunk: its page title and heading path,
/// then the prose.
///
/// `chunk` splits *at* headings and drops the heading line, so a section's body
/// often never names its own subject — the passage under "Why scaled dot
/// product won" does not contain that phrase, and a query asking exactly that
/// had nothing to match. Restoring the title and heading gives each passage the
/// context a reader has from the page around it.
fn embed_text(chunk: &chunk::Chunk, title: Option<&str>) -> String {
    let mut out = String::new();
    if let Some(title) = title {
        out.push_str(title);
    }
    if !chunk.heading.is_empty() {
        if !out.is_empty() {
            out.push_str(" › ");
        }
        out.push_str(&chunk.heading);
    }
    if !out.is_empty() {
        out.push_str("\n\n");
    }
    out.push_str(&chunk.text);
    out
}

/// Chunks embedded per round trip to the store.
const EMBED_GROUP: usize = 32;

/// Frontmatter fields the index stores for filtering and boosting.
#[derive(Clone, Default)]
struct PageMeta {
    title: Option<String>,
    kind: Option<String>,
    status: Option<String>,
    tags: Vec<String>,
    created: Option<String>,
    updated: Option<String>,
    year: Option<i32>,
}

impl From<&Meta> for PageMeta {
    fn from(meta: &Meta) -> PageMeta {
        // Pages with missing or invalid frontmatter still index; they simply
        // carry no metadata to filter on.
        let Meta::Valid(fm) = meta else {
            return PageMeta::default();
        };
        PageMeta {
            title: Some(fm.title.clone()),
            kind: Some(format!("{:?}", fm.kind).to_lowercase()),
            status: Some(format!("{:?}", fm.status).to_lowercase()),
            tags: fm.tags.clone(),
            created: Some(fm.created.clone()),
            updated: Some(fm.updated.clone()),
            year: fm.year.map(|y| y as i32),
        }
    }
}

/// Identity of a chunk's text, so an unchanged chunk is not re-embedded.
/// FNV-1a: not cryptographic, but this only has to notice edits.
fn content_hash(text: &str) -> String {
    let mut h: u64 = 0xcbf29ce484222325;
    for b in text.as_bytes() {
        h ^= *b as u64;
        h = h.wrapping_mul(0x100000001b3);
    }
    format!("{h:016x}")
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn content_hash_tracks_edits() {
        let a = content_hash("attention is all you need");
        assert_eq!(a, content_hash("attention is all you need"));
        assert_ne!(a, content_hash("attention is all you needs"));
        assert_eq!(a.len(), 16);
    }

    #[test]
    fn missing_frontmatter_still_indexes() {
        let meta = PageMeta::from(&Meta::Missing);
        assert!(meta.title.is_none());
        assert!(meta.tags.is_empty());
    }
}
