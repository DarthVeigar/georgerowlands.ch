//! Explicit, typed error handling for the wiki tooling.
//!
//! We deliberately avoid `anyhow`: defining our own error enum shows how Rust's
//! error model actually works — `Display` + `std::error::Error` for the trait
//! object chain, and `From` impls so the `?` operator can convert foreign errors
//! into ours automatically.

use std::fmt;
use std::path::PathBuf;

#[derive(Debug)]
pub enum WikiError {
    /// The vault path does not exist or is not a directory.
    VaultNotFound(PathBuf),
    /// An I/O error, carrying the path we were touching for context.
    Io { path: PathBuf, source: std::io::Error },
    /// YAML frontmatter that exists but failed to deserialize.
    Yaml { path: PathBuf, source: serde_yaml_ng::Error },
    /// Failure serializing `--format json` output.
    Json(serde_json::Error),
    /// An HTTP request (e.g. `wiki fetch`) failed.
    Http { url: String, source: Box<ureq::Error> },
    /// A fetch input was invalid (e.g. an unparseable arXiv id).
    Fetch(String),
}

impl fmt::Display for WikiError {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        match self {
            WikiError::VaultNotFound(p) => {
                write!(f, "vault not found (not a directory): {}", p.display())
            }
            WikiError::Io { path, source } => {
                write!(f, "i/o error at {}: {source}", path.display())
            }
            WikiError::Yaml { path, source } => {
                write!(f, "invalid frontmatter in {}: {source}", path.display())
            }
            WikiError::Json(source) => write!(f, "json error: {source}"),
            WikiError::Http { url, source } => write!(f, "http request to {url} failed: {source}"),
            WikiError::Fetch(msg) => write!(f, "fetch error: {msg}"),
        }
    }
}

impl std::error::Error for WikiError {
    fn source(&self) -> Option<&(dyn std::error::Error + 'static)> {
        match self {
            WikiError::Io { source, .. } => Some(source),
            WikiError::Yaml { source, .. } => Some(source),
            WikiError::Json(source) => Some(source),
            WikiError::Http { source, .. } => Some(source),
            WikiError::VaultNotFound(_) | WikiError::Fetch(_) => None,
        }
    }
}

// `serde_json::Error` carries enough context on its own, so a blanket `From`
// is fine and lets us use `?` directly on serialization calls.
impl From<serde_json::Error> for WikiError {
    fn from(source: serde_json::Error) -> Self {
        WikiError::Json(source)
    }
}

/// Helper to attach a path to a bare `std::io::Error` (which has none).
pub fn io_at(path: impl Into<PathBuf>) -> impl FnOnce(std::io::Error) -> WikiError {
    let path = path.into();
    move |source| WikiError::Io { path, source }
}
