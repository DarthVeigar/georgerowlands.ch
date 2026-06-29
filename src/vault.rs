//! Vault discovery and the in-memory [`Page`] model shared by `lint` and `search`.

use std::collections::HashSet;
use std::fs;
use std::path::{Path, PathBuf};

use walkdir::WalkDir;

use crate::error::{io_at, WikiError};
use crate::frontmatter::{self, Meta};
use crate::links::{self, NotebookRef, Ref};

/// Root-level markdown files that are contracts/logs, not synthesized pages,
/// and so are exempt from frontmatter/link rules.
const EXEMPT_FILES: &[&str] = &["CLAUDE.md", "log.md"];

/// A single synthesized wiki page.
pub struct Page {
    /// Absolute path on disk.
    pub path: PathBuf,
    /// Path relative to the vault root (for display, e.g. `concepts/foo.md`).
    pub rel: String,
    /// Filename without `.md`: the wikilink target other pages use.
    pub slug: String,
    /// Parsed frontmatter (or why it failed).
    pub meta: Meta,
    /// Body text after the frontmatter fence.
    pub body: String,
    /// Outbound wikilinks found in the body.
    pub links: Vec<Ref>,
    /// Image references found in the body.
    pub images: Vec<Ref>,
    /// `notebook` embed directives found in the body.
    pub notebooks: Vec<NotebookRef>,
}

/// A loaded vault: its root plus every synthesized page.
pub struct Vault {
    pub root: PathBuf,
    pub pages: Vec<Page>,
}

impl Vault {
    /// Walk `root`, loading every `.md` page except `raw/**` and the exempt
    /// root files.
    pub fn load(root: impl AsRef<Path>) -> Result<Vault, WikiError> {
        let root = root.as_ref();
        if !root.is_dir() {
            return Err(WikiError::VaultNotFound(root.to_path_buf()));
        }
        let root = fs::canonicalize(root).map_err(io_at(root))?;
        let raw_dir = root.join("raw");

        let mut pages = Vec::new();
        for entry in WalkDir::new(&root).into_iter().filter_map(Result::ok) {
            let path = entry.path();
            if !is_markdown(path) || path.starts_with(&raw_dir) {
                continue;
            }
            let file_name = path.file_name().and_then(|n| n.to_str()).unwrap_or("");
            // Exempt files only when they sit at the vault root.
            if EXEMPT_FILES.contains(&file_name) && path.parent() == Some(root.as_path()) {
                continue;
            }

            let content = fs::read_to_string(path).map_err(io_at(path))?;
            let (_, body) = frontmatter::split(&content);
            let body = body.to_string();
            pages.push(Page {
                rel: rel_display(&root, path),
                slug: file_name.trim_end_matches(".md").to_string(),
                meta: frontmatter::parse(&content),
                links: links::wikilinks(&body),
                images: links::images(&body),
                notebooks: links::notebook_embeds(&body),
                body,
                path: path.to_path_buf(),
            });
        }
        pages.sort_by(|a, b| a.rel.cmp(&b.rel));
        Ok(Vault { root, pages })
    }

    /// The set of slugs that wikilinks can resolve to.
    pub fn slugs(&self) -> HashSet<&str> {
        self.pages.iter().map(|p| p.slug.as_str()).collect()
    }

    /// Does `path` (relative to the vault root) exist on disk?
    pub fn path_exists(&self, rel: &str) -> bool {
        self.root.join(rel).exists()
    }
}

fn is_markdown(path: &Path) -> bool {
    path.is_file() && path.extension().and_then(|e| e.to_str()) == Some("md")
}

fn rel_display(root: &Path, path: &Path) -> String {
    path.strip_prefix(root)
        .unwrap_or(path)
        .to_string_lossy()
        .replace('\\', "/")
}
