//! The source registry: every raw source a page cites, addressed by a content hash.
//!
//! Two files split what is public from what is not:
//!
//! * `<vault>/sources.json` (public): id -> what the source is (kind, title, link).
//!   Private sources carry only a general label, such as the course they come from.
//! * `<vault>/raw/manifest.json` (private, lives with `raw/`): id -> the file under `raw/`.
//!
//! Pages cite `"src:<id>"`, so nothing about a private file leaks through a page. The id is
//! the first [`ID_LEN`] hex characters of the source's SHA-256, which also lets `wiki lint`
//! prove that a source in `raw/` has not changed since it was registered.

use std::collections::BTreeMap;
use std::fs;
use std::io::{self, Read};
use std::path::{Path, PathBuf};

use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};
use walkdir::WalkDir;

use crate::error::{io_at, WikiError};

/// Hex characters of the SHA-256 kept as the id.
pub const ID_LEN: usize = 10;
/// How a page cites a registered source in `sources:` or `raw:`.
pub const PREFIX: &str = "src:";

pub const REGISTRY_FILE: &str = "sources.json";
pub const MANIFEST_FILE: &str = "raw/manifest.json";

/// What a source is, as readers may see it.
#[derive(Debug, Clone, Serialize, Deserialize, PartialEq, Eq)]
pub struct Source {
    /// paper | book | article | video | lecture | notes
    pub kind: String,
    /// The work's title, or for a private source only a general label (e.g. its course).
    pub title: String,
    /// The part of the work this file is, when it is one of several (a book's chapter).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub part: Option<String>,
    /// A public link, as precise as the work allows (the chapter's own page if it has one).
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub url: Option<String>,
    /// The file is not public, so the site shows the title alone.
    #[serde(default, skip_serializing_if = "is_false")]
    pub private: bool,
    /// Not shown on the site at all (e.g. my own earlier notes carried over in a migration).
    #[serde(default, skip_serializing_if = "is_false")]
    pub hidden: bool,
}

fn is_false(b: &bool) -> bool {
    !*b
}

pub type Registry = BTreeMap<String, Source>;
/// id -> path relative to `raw/`.
pub type Manifest = BTreeMap<String, String>;

/// The id a page cites, if `cite` is a `src:` reference.
pub fn cited_id(cite: &str) -> Option<&str> {
    cite.strip_prefix(PREFIX)
}

/// Load the public registry. A vault without one has no registered sources.
pub fn load_registry(vault_root: &Path) -> Result<Registry, WikiError> {
    load_json(&vault_root.join(REGISTRY_FILE))
}

/// Load the private manifest, or `None` when `raw/` (and so the manifest) is not present,
/// as in a public clone.
pub fn load_manifest(vault_root: &Path) -> Result<Option<Manifest>, WikiError> {
    let path = vault_root.join(MANIFEST_FILE);
    if !path.exists() {
        return Ok(None);
    }
    load_json(&path).map(Some)
}

fn load_json<T: Default + for<'de> Deserialize<'de>>(path: &Path) -> Result<T, WikiError> {
    if !path.exists() {
        return Ok(T::default());
    }
    let text = fs::read_to_string(path).map_err(io_at(path))?;
    serde_json::from_str(&text).map_err(WikiError::Json)
}

/// Write a registry or manifest: sorted by id, tab-indented, one trailing newline.
fn save_json<T: Serialize>(path: &Path, value: &T) -> Result<(), WikiError> {
    let mut out = Vec::new();
    let fmt = serde_json::ser::PrettyFormatter::with_indent(b"\t");
    let mut ser = serde_json::Serializer::with_formatter(&mut out, fmt);
    value.serialize(&mut ser).map_err(WikiError::Json)?;
    out.push(b'\n');
    fs::write(path, out).map_err(io_at(path))
}

/// SHA-256 of a source, as lowercase hex. A file hashes its bytes. A directory (a paper's
/// LaTeX tree) hashes the lines `<relative path>\0<file hash>\n` of all its files, sorted,
/// so the result does not depend on the order the filesystem lists them in.
pub fn hash_source(path: &Path) -> Result<String, WikiError> {
    if path.is_file() {
        return hash_file(path);
    }
    let mut lines = Vec::new();
    for entry in WalkDir::new(path).into_iter().filter_map(Result::ok) {
        if !entry.file_type().is_file() {
            continue;
        }
        let rel = entry.path().strip_prefix(path).unwrap_or(entry.path());
        let rel = rel.to_string_lossy().replace('\\', "/");
        lines.push(format!("{rel}\0{}\n", hash_file(entry.path())?));
    }
    lines.sort();
    Ok(hex(&Sha256::digest(lines.concat().as_bytes())))
}

fn hash_file(path: &Path) -> Result<String, WikiError> {
    let mut file = fs::File::open(path).map_err(io_at(path))?;
    let mut hasher = Sha256::new();
    let mut buf = vec![0u8; 1 << 20];
    loop {
        let n = file.read(&mut buf).map_err(io_at(path))?;
        if n == 0 {
            break;
        }
        hasher.update(&buf[..n]);
    }
    Ok(hex(&hasher.finalize()))
}

fn hex(bytes: &[u8]) -> String {
    bytes.iter().map(|b| format!("{b:02x}")).collect()
}

/// The result of registering a source.
#[derive(Debug, Serialize)]
pub struct Added {
    pub id: String,
    /// Path under `raw/`.
    pub path: String,
    /// It was registered already (same content, same path), so nothing changed.
    pub existing: bool,
}

/// Register the source at `path` (under the vault's `raw/`): hash it, add it to the
/// manifest and the registry, and return the id pages should cite as `src:<id>`.
pub fn add(vault_root: &Path, path: &Path, source: Source) -> Result<Added, WikiError> {
    let raw_dir = vault_root.join("raw");
    let full = resolve_in_raw(vault_root, path)?;
    let rel = full
        .strip_prefix(fs::canonicalize(&raw_dir).map_err(io_at(&raw_dir))?)
        .map_err(|_| WikiError::Source(format!("{} is not inside raw/", path.display())))?
        .to_string_lossy()
        .replace('\\', "/");

    let id = hash_source(&full)?[..ID_LEN].to_string();
    let mut manifest = load_manifest(vault_root)?.unwrap_or_default();
    let mut registry = load_registry(vault_root)?;

    if let Some(known) = manifest.get(&id) {
        if *known != rel {
            return Err(WikiError::Source(format!(
                "{rel} has the same content as {known}, already registered as {PREFIX}{id}"
            )));
        }
        if registry.contains_key(&id) {
            return Ok(Added { id, path: rel, existing: true });
        }
    }
    if source.private && source.url.is_some() {
        return Err(WikiError::Source("a private source cannot have a url".into()));
    }

    manifest.insert(id.clone(), rel.clone());
    registry.insert(id.clone(), source);
    save_json(&vault_root.join(MANIFEST_FILE), &manifest)?;
    save_json(&vault_root.join(REGISTRY_FILE), &registry)?;
    Ok(Added { id, path: rel, existing: false })
}

/// Accept a path relative to the working directory, to the vault (`raw/...`), or to `raw/`.
fn resolve_in_raw(vault_root: &Path, path: &Path) -> Result<PathBuf, WikiError> {
    let candidates = [path.to_path_buf(), vault_root.join(path), vault_root.join("raw").join(path)];
    for candidate in &candidates {
        if candidate.exists() {
            return fs::canonicalize(candidate).map_err(io_at(candidate));
        }
    }
    Err(WikiError::Io {
        path: path.to_path_buf(),
        source: io::Error::new(io::ErrorKind::NotFound, "source not found"),
    })
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn directory_hash_ignores_listing_order_but_not_names() {
        let dir = std::env::temp_dir().join(format!("wiki-src-hash-{}", std::process::id()));
        fs::create_dir_all(dir.join("sub")).unwrap();
        fs::write(dir.join("a.tex"), "alpha").unwrap();
        fs::write(dir.join("sub/b.tex"), "beta").unwrap();
        let first = hash_source(&dir).unwrap();
        assert_eq!(first, hash_source(&dir).unwrap());

        fs::rename(dir.join("a.tex"), dir.join("c.tex")).unwrap();
        assert_ne!(first, hash_source(&dir).unwrap(), "a renamed file must change the hash");
        fs::remove_dir_all(&dir).unwrap();
    }

    #[test]
    fn reads_cited_ids() {
        assert_eq!(cited_id("src:0123456789"), Some("0123456789"));
        assert_eq!(cited_id("raw/papers/x.pdf"), None);
        assert_eq!(cited_id("[[attention-2017]]"), None);
    }
}
