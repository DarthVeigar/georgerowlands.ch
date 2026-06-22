//! `wiki fetch <arxiv>`: the deterministic acquisition step.
//!
//! It downloads the PDF and the e-print source, unpacks the source tree (which
//! keeps every `.tex`, `.bbl`, and figure), and copies already-embeddable
//! figures into `assets/<slug>/`. It does NOT try to find the "main" `.tex` or
//! flatten includes: reading and assembling the LaTeX, and choosing which
//! figures to use, is the agent's job (see `vault/CLAUDE.md`).

use std::fs;
use std::io::Read;
use std::path::{Path, PathBuf};

use serde::Serialize;

use crate::error::{io_at, WikiError};

/// Generous cap on a single download (some papers are large).
const MAX_BYTES: u64 = 200 * 1024 * 1024;

/// Figure formats that embed directly in Obsidian / a markdown bundler.
const EMBEDDABLE: &[&str] = &["png", "jpg", "jpeg", "gif", "svg", "webp"];
/// Figure formats that need conversion before they can go in a note.
const CONVERTIBLE: &[&str] = &["pdf", "eps", "ps"];

#[derive(Debug, Serialize)]
pub struct Fetched {
    pub id: String,
    pub slug: String,
    pub pdf: PathBuf,
    pub source_dir: Option<PathBuf>,
    pub tex_files: Vec<String>,
    /// Embeddable figures found in the source tree.
    pub figures_embeddable: Vec<String>,
    /// Figures that need converting (pdf/eps) before embedding.
    pub figures_convertible: Vec<String>,
    /// Embeddable figures copied into `assets/<slug>/`.
    pub figures_copied: Vec<String>,
    pub other_files: Vec<String>,
    pub has_readme: bool,
    pub warnings: Vec<String>,
}

/// Download + unpack one arXiv paper into the vault's `raw/papers/`.
pub fn fetch(
    vault_root: &Path,
    input: &str,
    slug_override: Option<&str>,
    copy_figures: bool,
) -> Result<Fetched, WikiError> {
    let id = normalize_id(input)?;
    let slug = slug_override
        .map(str::to_string)
        .unwrap_or_else(|| id.replace('/', "-"));

    let papers = vault_root.join("raw").join("papers");
    fs::create_dir_all(&papers).map_err(io_at(&papers))?;

    let mut warnings = Vec::new();

    // 1. PDF
    let pdf_bytes = download(&format!("https://arxiv.org/pdf/{id}"))?;
    if !pdf_bytes.starts_with(b"%PDF") {
        warnings.push("downloaded PDF does not start with %PDF; arXiv may have returned an error page".into());
    }
    let pdf_path = papers.join(format!("{slug}.pdf"));
    fs::write(&pdf_path, &pdf_bytes).map_err(io_at(&pdf_path))?;

    // 2. e-print source
    let src_bytes = download(&format!("https://arxiv.org/e-print/{id}"))?;
    let source_dir = papers.join(format!("{slug}-src"));
    let have_source = unpack_eprint(&src_bytes, &source_dir, &mut warnings)?;

    // 3. Inventory + optional figure copy
    let mut f = Fetched {
        id,
        slug: slug.clone(),
        pdf: rel(vault_root, &pdf_path),
        source_dir: have_source.then(|| rel(vault_root, &source_dir)),
        tex_files: Vec::new(),
        figures_embeddable: Vec::new(),
        figures_convertible: Vec::new(),
        figures_copied: Vec::new(),
        other_files: Vec::new(),
        has_readme: false,
        warnings,
    };
    if have_source {
        inventory(&source_dir, &mut f);
        if copy_figures {
            copy_embeddable_figures(vault_root, &source_dir, &slug, &mut f)?;
        }
    }
    Ok(f)
}

/// Normalize an arXiv id from a bare id, `arXiv:id`, or an abs/pdf URL.
fn normalize_id(input: &str) -> Result<String, WikiError> {
    let s = input.trim();
    let s = s
        .strip_prefix("arXiv:")
        .or_else(|| s.strip_prefix("arxiv:"))
        .unwrap_or(s);
    // From a URL, keep everything after /abs/ or /pdf/ (preserves old-style ids).
    let id = if let Some(i) = s.find("/abs/") {
        &s[i + 5..]
    } else if let Some(i) = s.find("/pdf/") {
        &s[i + 5..]
    } else {
        s
    };
    let id = id.trim_end_matches(".pdf").trim_matches('/').to_string();

    let new_style = {
        let base = id.split('v').next().unwrap_or(&id);
        match base.split_once('.') {
            Some((a, b)) => {
                a.len() == 4
                    && a.bytes().all(|c| c.is_ascii_digit())
                    && (4..=5).contains(&b.len())
                    && b.bytes().all(|c| c.is_ascii_digit())
            }
            None => false,
        }
    };
    // Old-style ids (e.g. hep-th/9901001) contain a category slash; accept them.
    if new_style || id.contains('/') {
        Ok(id)
    } else {
        Err(WikiError::Fetch(format!("could not parse arXiv id from {input:?}")))
    }
}

fn download(url: &str) -> Result<Vec<u8>, WikiError> {
    let http_err = |e: ureq::Error| WikiError::Http { url: url.to_string(), source: Box::new(e) };
    let mut resp = ureq::get(url).call().map_err(http_err)?;
    resp.body_mut()
        .with_config()
        .limit(MAX_BYTES)
        .read_to_vec()
        .map_err(http_err)
}

/// Decode the e-print bytes into `dir`. Returns whether a source tree was written.
fn unpack_eprint(bytes: &[u8], dir: &Path, warnings: &mut Vec<String>) -> Result<bool, WikiError> {
    if bytes.starts_with(&[0x1f, 0x8b]) {
        // gzip: decompress, then it is either a tar or a single file.
        let decomp = gunzip(bytes)?;
        reset_dir(dir)?;
        if is_tar(&decomp) {
            unpack_tar(&decomp, dir)?;
        } else {
            let f = dir.join("main.tex");
            fs::write(&f, &decomp).map_err(io_at(&f))?;
        }
        Ok(true)
    } else if bytes.starts_with(b"%PDF") {
        warnings.push("no LaTeX source on arXiv (PDF-only submission)".into());
        Ok(false)
    } else if is_tar(bytes) {
        reset_dir(dir)?;
        unpack_tar(bytes, dir)?;
        Ok(true)
    } else {
        warnings.push("unrecognized e-print format; saved undecoded as eprint.bin".into());
        reset_dir(dir)?;
        let f = dir.join("eprint.bin");
        fs::write(&f, bytes).map_err(io_at(&f))?;
        Ok(true)
    }
}

fn gunzip(bytes: &[u8]) -> Result<Vec<u8>, WikiError> {
    let mut out = Vec::new();
    flate2::read::GzDecoder::new(bytes)
        .read_to_end(&mut out)
        .map_err(io_at("<gzip stream>"))?;
    Ok(out)
}

/// POSIX tar archives carry the magic `ustar` at byte offset 257.
fn is_tar(b: &[u8]) -> bool {
    b.len() > 262 && &b[257..262] == b"ustar"
}

fn unpack_tar(bytes: &[u8], dir: &Path) -> Result<(), WikiError> {
    // `tar`'s unpack sanitizes entry paths, preventing writes outside `dir`.
    tar::Archive::new(bytes).unpack(dir).map_err(io_at(dir))
}

fn reset_dir(dir: &Path) -> Result<(), WikiError> {
    if dir.exists() {
        fs::remove_dir_all(dir).map_err(io_at(dir))?;
    }
    fs::create_dir_all(dir).map_err(io_at(dir))
}

fn inventory(source_dir: &Path, f: &mut Fetched) {
    for entry in walkdir::WalkDir::new(source_dir).into_iter().filter_map(Result::ok) {
        let path = entry.path();
        if !path.is_file() {
            continue;
        }
        let name = path.file_name().and_then(|n| n.to_str()).unwrap_or("");
        let relpath = rel(source_dir, path).to_string_lossy().into_owned();
        if name.starts_with("00README") {
            f.has_readme = true;
        }
        match ext(path).as_deref() {
            Some("tex") => f.tex_files.push(relpath),
            Some(e) if EMBEDDABLE.contains(&e) => f.figures_embeddable.push(relpath),
            Some(e) if CONVERTIBLE.contains(&e) => f.figures_convertible.push(relpath),
            _ => f.other_files.push(relpath),
        }
    }
    f.tex_files.sort();
    f.figures_embeddable.sort();
    f.figures_convertible.sort();
    f.other_files.sort();
}

/// Copy embeddable figures into `assets/<slug>/`, preserving their subpaths.
fn copy_embeddable_figures(
    vault_root: &Path,
    source_dir: &Path,
    slug: &str,
    f: &mut Fetched,
) -> Result<(), WikiError> {
    if f.figures_embeddable.is_empty() {
        return Ok(());
    }
    let dest_root = vault_root.join("assets").join(slug);
    for relpath in &f.figures_embeddable {
        let from = source_dir.join(relpath);
        let to = dest_root.join(relpath);
        if let Some(parent) = to.parent() {
            fs::create_dir_all(parent).map_err(io_at(parent))?;
        }
        fs::copy(&from, &to).map_err(io_at(&to))?;
        f.figures_copied.push(rel(vault_root, &to).to_string_lossy().into_owned());
    }
    f.figures_copied.sort();
    Ok(())
}

fn ext(path: &Path) -> Option<String> {
    path.extension().and_then(|e| e.to_str()).map(|e| e.to_lowercase())
}

fn rel(root: &Path, path: &Path) -> PathBuf {
    path.strip_prefix(root).unwrap_or(path).to_path_buf()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn normalizes_ids_and_urls() {
        assert_eq!(normalize_id("1512.03385").unwrap(), "1512.03385");
        assert_eq!(normalize_id("arXiv:1706.03762v5").unwrap(), "1706.03762v5");
        assert_eq!(normalize_id("https://arxiv.org/abs/1512.03385").unwrap(), "1512.03385");
        assert_eq!(normalize_id("https://arxiv.org/pdf/1512.03385.pdf").unwrap(), "1512.03385");
        assert!(normalize_id("not-an-id").is_err());
    }

    #[test]
    fn detects_tar_magic() {
        let mut buf = vec![0u8; 300];
        buf[257..262].copy_from_slice(b"ustar");
        assert!(is_tar(&buf));
        assert!(!is_tar(b"%PDF-1.5"));
    }
}
