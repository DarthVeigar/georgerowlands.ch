//! Explicit, typed error handling for the wiki tooling.
//!
//! We deliberately avoid `anyhow`: defining our own error enum shows how Rust's
//! error model actually works: `Display` + `std::error::Error` for the trait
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
    /// Registering a source failed (outside raw/, duplicate content, private with a url).
    Source(String),
    /// A LanceDB (search index) operation failed.
    #[cfg(feature = "search")]
    LanceDb(lancedb::Error),
    /// Building an Arrow record batch for the index failed.
    #[cfg(feature = "search")]
    Arrow(arrow::error::ArrowError),
    /// Misuse of the search store (e.g. semantic search without a vector).
    #[cfg(feature = "search")]
    Search(String),
    /// An error the daemon already formatted. Passed through verbatim so the
    /// message does not collect a second prefix on its way to the user.
    #[cfg(feature = "search")]
    Daemon(String),
    /// Loading the embedding model's tokenizer failed.
    #[cfg(feature = "search")]
    Tokenizer(tokenizers::Error),
    /// Loading or running the embedding model failed (hf-hub download,
    /// weight load, or a tensor shape the model rejected).
    #[cfg(feature = "search")]
    Embed(String),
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
            WikiError::Source(msg) => write!(f, "source error: {msg}"),
            #[cfg(feature = "search")]
            WikiError::LanceDb(source) => write!(f, "search index error: {source}"),
            #[cfg(feature = "search")]
            WikiError::Arrow(source) => write!(f, "arrow error: {source}"),
            #[cfg(feature = "search")]
            WikiError::Search(msg) => write!(f, "search error: {msg}"),
            #[cfg(feature = "search")]
            WikiError::Daemon(msg) => write!(f, "{msg}"),
            #[cfg(feature = "search")]
            WikiError::Tokenizer(source) => write!(f, "tokenizer error: {source}"),
            #[cfg(feature = "search")]
            WikiError::Embed(msg) => write!(f, "embedding error: {msg}"),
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
            #[cfg(feature = "search")]
            WikiError::LanceDb(source) => Some(source),
            #[cfg(feature = "search")]
            WikiError::Arrow(source) => Some(source),
            #[cfg(feature = "search")]
            WikiError::Search(_) | WikiError::Daemon(_) => None,
            #[cfg(feature = "search")]
            WikiError::Tokenizer(source) => Some(&**source),
            #[cfg(feature = "search")]
            WikiError::Embed(_) => None,
            WikiError::VaultNotFound(_) | WikiError::Fetch(_) | WikiError::Source(_) => None,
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

// Same reasoning for the two search-index error types: the underlying error
// already says which operation failed, so `?` can convert them directly.
#[cfg(feature = "search")]
impl From<lancedb::Error> for WikiError {
    fn from(source: lancedb::Error) -> Self {
        WikiError::LanceDb(source)
    }
}

#[cfg(feature = "search")]
impl From<arrow::error::ArrowError> for WikiError {
    fn from(source: arrow::error::ArrowError) -> Self {
        WikiError::Arrow(source)
    }
}

#[cfg(feature = "search")]
impl From<tokenizers::Error> for WikiError {
    fn from(source: tokenizers::Error) -> Self {
        WikiError::Tokenizer(source)
    }
}

/// Helper to attach a path to a bare `std::io::Error` (which has none).
pub fn io_at(path: impl Into<PathBuf>) -> impl FnOnce(std::io::Error) -> WikiError {
    let path = path.into();
    move |source| WikiError::Io { path, source }
}
