//! The mechanical lint pass. Semantic checks (contradictions, stale claims,
//! gaps) are the agent's job; see the `review` skill.

use std::collections::HashSet;
use std::fs;
use std::path::Path;

use serde::Serialize;

use crate::frontmatter::{Frontmatter, Meta, PageType};
use crate::links;
use crate::sources::{self, Manifest, Registry};
use crate::vault::{Page, Vault};

/// Allowed tags, mirroring the taxonomy in `.agents/skills/writing/SKILL.md`.
const TAXONOMY: &[&str] = &[
    "architecture", "cnn", "transformer", "optimization", "training", "math",
    "linear-algebra", "probability", "generative", "diffusion", "attention",
    "embeddings", "theory", "paper", "reference", "security",
];

#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize)]
#[serde(rename_all = "lowercase")]
pub enum Severity {
    Error,
    Warning,
}

#[derive(Debug, Serialize)]
pub struct Finding {
    pub severity: Severity,
    pub page: String,
    #[serde(skip_serializing_if = "Option::is_none")]
    pub line: Option<usize>,
    pub rule: &'static str,
    pub message: String,
}

#[derive(Debug, Serialize)]
pub struct Report {
    pub findings: Vec<Finding>,
    pub pages: usize,
}

impl Report {
    pub fn has_errors(&self) -> bool {
        self.findings.iter().any(|f| f.severity == Severity::Error)
    }
    pub fn error_count(&self) -> usize {
        self.findings.iter().filter(|f| f.severity == Severity::Error).count()
    }
    pub fn warning_count(&self) -> usize {
        self.findings.iter().filter(|f| f.severity == Severity::Warning).count()
    }
}

/// Run every mechanical check over the vault.
pub fn run(vault: &Vault) -> Report {
    let mut findings = Vec::new();
    let slugs = vault.slugs();
    let hidden: HashSet<&str> = vault
        .pages
        .iter()
        .filter(|p| matches!(&p.meta, Meta::Valid(fm) if fm.hidden))
        .map(|p| p.slug.as_str())
        .collect();
    let linked = inbound_targets(vault);
    let registry = match sources::load_registry(&vault.root) {
        Ok(r) => r,
        Err(e) => {
            findings.push(file_err(sources::REGISTRY_FILE, "registry", format!("cannot read: {e}")));
            Registry::new()
        }
    };

    for page in &vault.pages {
        check_frontmatter(page, &mut findings);
        check_wikilinks(page, &slugs, &mut findings);
        check_hidden_links(page, &hidden, &mut findings);
        check_images(page, &mut findings);
        check_notebooks(page, vault, &mut findings);
        check_orphan(page, &linked, &mut findings);
        check_raw_names(&page.rel, &page.body, &mut findings);
        if let Meta::Valid(fm) = &page.meta {
            check_tags(page, fm, &mut findings);
            check_sources(page, fm, &registry, &slugs, &mut findings);
        }
    }

    let log = fs::read_to_string(vault.root.join(LOG_FILE)).unwrap_or_default();
    check_raw_names(LOG_FILE, &log, &mut findings);
    check_registry(vault, &registry, &log, &mut findings);

    Report { findings, pages: vault.pages.len() }
}

const LOG_FILE: &str = "log.md";

/// A note body or the log names a raw file (`raw/lectures/x.pdf`) instead of citing its id.
/// The bare layer folders (`raw/papers/`) are fine: they name no source.
fn check_raw_names(file: &str, text: &str, out: &mut Vec<Finding>) {
    let re = regex::Regex::new(r"raw/[a-z]+/[A-Za-z0-9_*{]").expect("valid regex");
    for (i, line) in text.lines().enumerate() {
        if let Some(m) = re.find(line) {
            out.push(Finding {
                severity: Severity::Error,
                page: file.to_string(),
                line: Some(i + 1),
                rule: "raw-name",
                message: format!("names a raw file ({}...): cite it as src:<id> instead", m.as_str()),
            });
        }
    }
}

/// A finding about a vault file rather than a page (the registry or the manifest).
fn file_err(file: &str, rule: &'static str, message: String) -> Finding {
    Finding { severity: Severity::Error, page: file.to_string(), line: None, rule, message }
}
fn file_warn(file: &str, rule: &'static str, message: String) -> Finding {
    Finding { severity: Severity::Warning, page: file.to_string(), line: None, rule, message }
}

fn err(page: &Page, line: Option<usize>, rule: &'static str, message: String) -> Finding {
    Finding { severity: Severity::Error, page: page.rel.clone(), line, rule, message }
}
fn warn(page: &Page, line: Option<usize>, rule: &'static str, message: String) -> Finding {
    Finding { severity: Severity::Warning, page: page.rel.clone(), line, rule, message }
}

fn check_frontmatter(page: &Page, out: &mut Vec<Finding>) {
    match &page.meta {
        Meta::Missing => out.push(err(page, None, "frontmatter", "missing YAML frontmatter".into())),
        Meta::Invalid(msg) => out.push(err(page, None, "frontmatter", format!("invalid frontmatter: {msg}"))),
        Meta::Valid(_) => {}
    }
}

fn check_wikilinks(page: &Page, slugs: &HashSet<&str>, out: &mut Vec<Finding>) {
    for link in &page.links {
        if !slugs.contains(link.target.as_str()) {
            out.push(err(page, Some(link.line), "broken-link",
                format!("[[{}]] has no matching page", link.target)));
        }
    }
}

/// A published page that links to a hidden one shows that link as unresolved on the site.
fn check_hidden_links(page: &Page, hidden: &HashSet<&str>, out: &mut Vec<Finding>) {
    // A hidden page may link wherever it likes, and the index is a catalog for agents that
    // keeps listing hidden notes, not a page on the site.
    if matches!(&page.meta, Meta::Valid(fm) if fm.hidden || fm.kind == PageType::Index) {
        return;
    }
    for link in &page.links {
        if hidden.contains(link.target.as_str()) {
            out.push(warn(page, Some(link.line), "hidden-link",
                format!("[[{}]] is hidden, so the link renders as unresolved on the site", link.target)));
        }
    }
}

fn check_images(page: &Page, out: &mut Vec<Finding>) {
    let dir = page.path.parent();
    for img in &page.images {
        // Skip remote images.
        if img.target.starts_with("http://") || img.target.starts_with("https://") {
            continue;
        }
        let resolved = match dir {
            Some(d) => d.join(&img.target),
            None => continue,
        };
        if !resolved.exists() {
            out.push(err(page, Some(img.line), "missing-asset",
                format!("image not found: {}", img.target)));
        }
    }
}

fn check_notebooks(page: &Page, vault: &Vault, out: &mut Vec<Finding>) {
    if page.notebooks.is_empty() {
        return;
    }
    // notebooks/ is a sibling of the vault root (e.g. <repo>/notebooks, <repo>/vault).
    let Some(nb_dir) = vault.root.parent().map(|p| p.join("notebooks")) else {
        return;
    };
    for emb in &page.notebooks {
        let line = Some(emb.line);
        if emb.path.is_empty() {
            out.push(err(page, line, "notebook", "embed has no notebook path".into()));
            continue;
        }
        let file = nb_dir.join(&emb.path);
        if !file.exists() {
            out.push(err(page, line, "missing-notebook",
                format!("notebook not found: notebooks/{}", emb.path)));
            continue;
        }
        if emb.tags.is_empty() {
            out.push(err(page, line, "notebook",
                format!("embed of notebooks/{} lists no cells", emb.path)));
            continue;
        }
        // A marimo notebook is referenced by its .py source; its cells (named by their
        // marimo cell names) are read from the .ipynb that notebooks/run.py exports beside it.
        let file = if emb.path.ends_with(".py") {
            let exported = file.with_extension("ipynb");
            if !exported.exists() {
                out.push(err(page, line, "missing-notebook",
                    format!("notebooks/{} has not been exported (run notebooks/run.py)", emb.path)));
                continue;
            }
            exported
        } else {
            file
        };
        match read_notebook(&file) {
            Ok((tags, kinds)) => {
                for token in emb.tags.iter().chain(&emb.setup_tags) {
                    if let Some((lo, hi)) = parse_index_range(token) {
                        let total = kinds.len();
                        if lo < 1 || hi > total {
                            out.push(err(page, line, "notebook-cell",
                                format!("cell {token} out of range (1-{total}) in notebooks/{}", emb.path)));
                        } else if !kinds[lo - 1..hi].iter().any(|&code| code) {
                            out.push(err(page, line, "notebook-cell",
                                format!("no code cell at {token} in notebooks/{}", emb.path)));
                        }
                    } else if let Some((a, b)) = token.split_once("..") {
                        for t in [a.trim(), b.trim()] {
                            if !tags.contains(t) {
                                out.push(err(page, line, "notebook-cell",
                                    format!("no cell tagged '{t}' in notebooks/{}", emb.path)));
                            }
                        }
                    } else if !tags.contains(token) {
                        out.push(err(page, line, "notebook-cell",
                            format!("no cell tagged '{token}' in notebooks/{}", emb.path)));
                    }
                }
            }
            Err(e) => out.push(err(page, line, "notebook",
                format!("could not read notebooks/{}: {e}", emb.path))),
        }
    }
}

/// A `cells:` index token: `N` gives `(N, N)`, `N-M` gives `(min, max)`; `None` for tags
/// and tag ranges (they contain non-digits).
fn parse_index_range(token: &str) -> Option<(usize, usize)> {
    if let Ok(n) = token.parse::<usize>() {
        return Some((n, n));
    }
    let (a, b) = token.split_once('-')?;
    let (a, b) = (a.parse::<usize>().ok()?, b.parse::<usize>().ok()?);
    Some(if a <= b { (a, b) } else { (b, a) })
}

/// A notebook's declared code-cell tags (Jupyter tags, and marimo cell names in a notebook
/// exported from marimo), plus a per-cell "is a code cell" flag in order.
fn read_notebook(file: &Path) -> Result<(HashSet<String>, Vec<bool>), String> {
    let text = fs::read_to_string(file).map_err(|e| e.to_string())?;
    let json: serde_json::Value = serde_json::from_str(&text).map_err(|e| e.to_string())?;
    let mut tags = HashSet::new();
    let mut kinds = Vec::new();
    if let Some(cells) = json.get("cells").and_then(|c| c.as_array()) {
        for cell in cells {
            let is_code = cell.get("cell_type").and_then(|t| t.as_str()) == Some("code");
            kinds.push(is_code);
            if is_code {
                if let Some(arr) = cell.pointer("/metadata/tags").and_then(|t| t.as_array()) {
                    tags.extend(arr.iter().filter_map(|t| t.as_str()).map(str::to_string));
                }
                if let Some(name) = cell.pointer("/metadata/marimo/name").and_then(|n| n.as_str()) {
                    if name != "_" {
                        tags.insert(name.to_string());
                    }
                }
            }
        }
    }
    Ok((tags, kinds))
}

fn check_orphan(page: &Page, linked: &HashSet<String>, out: &mut Vec<Finding>) {
    // The index is the entry point; it is allowed to have no inbound links.
    if matches!(&page.meta, Meta::Valid(fm) if fm.kind == PageType::Index) {
        return;
    }
    if !linked.contains(&page.slug) {
        out.push(warn(page, None, "orphan", "no other page links here".into()));
    }
}

fn check_tags(page: &Page, fm: &Frontmatter, out: &mut Vec<Finding>) {
    for tag in &fm.tags {
        if !TAXONOMY.contains(&tag.as_str()) {
            out.push(warn(page, None, "unknown-tag",
                format!("tag '{tag}' is not in the taxonomy")));
        }
    }
}

fn check_sources(page: &Page, fm: &Frontmatter, registry: &Registry, slugs: &HashSet<&str>, out: &mut Vec<Finding>) {
    // `sources` entries: [[wikilinks]] to pages, or `src:<id>` into the source registry.
    for src in fm.sources.iter().chain(fm.raw.iter()) {
        if let Some(slug) = links::wikilink_target(src) {
            if !slugs.contains(slug.as_str()) {
                out.push(err(page, None, "broken-source",
                    format!("source [[{slug}]] has no matching page")));
            }
        } else if let Some(id) = sources::cited_id(src) {
            if !registry.contains_key(id) {
                out.push(err(page, None, "broken-source",
                    format!("source {src} is not in {}", sources::REGISTRY_FILE)));
            }
        } else {
            out.push(err(page, None, "source-path",
                format!("cite raw sources by id, not by path: register {src} with `wiki source add`")));
        }
    }
}

/// Registry-wide checks. Without the private `raw/` repo only the public half can be
/// checked. With it, every registered file must exist and still hash to its id, which is
/// what keeps `raw/` immutable.
fn check_registry(vault: &Vault, registry: &Registry, log: &str, out: &mut Vec<Finding>) {
    let file = sources::REGISTRY_FILE;
    for (id, src) in registry {
        if src.private && src.url.is_some() {
            out.push(file_err(file, "private-source", format!("{id} is private but has a url")));
        }
    }
    // The log counts as citing whatever it records having captured.
    let in_log: Vec<&str> = log
        .match_indices(sources::PREFIX)
        .filter_map(|(i, _)| log.get(i + sources::PREFIX.len()..i + sources::PREFIX.len() + sources::ID_LEN))
        .collect();
    let cited: HashSet<&str> = vault
        .pages
        .iter()
        .filter_map(|p| match &p.meta {
            Meta::Valid(fm) => Some(fm.sources.iter().chain(fm.raw.iter())),
            _ => None,
        })
        .flatten()
        .filter_map(|s| sources::cited_id(s))
        .chain(in_log)
        .collect();
    // Hidden sources (my own earlier notes) can be registered for the record without a citation.
    for (id, src) in registry {
        if !src.hidden && !cited.contains(id.as_str()) {
            out.push(file_warn(file, "unused-source", format!("{id} is registered but no page cites it")));
        }
    }

    let manifest: Manifest = match sources::load_manifest(&vault.root) {
        Ok(Some(m)) => m,
        Ok(None) => return, // a public clone: raw/ is not here to check
        Err(e) => {
            out.push(file_err(sources::MANIFEST_FILE, "manifest", format!("cannot read: {e}")));
            return;
        }
    };
    let file = sources::MANIFEST_FILE;
    for id in registry.keys() {
        if !manifest.contains_key(id) {
            out.push(file_err(file, "manifest", format!("{id} is registered but has no file in the manifest")));
        }
    }
    for (id, rel) in &manifest {
        if !registry.contains_key(id) {
            out.push(file_warn(file, "manifest", format!("{id} ({rel}) is not in {}", sources::REGISTRY_FILE)));
        }
        let path = vault.root.join("raw").join(rel);
        if !path.exists() {
            out.push(file_err(file, "missing-source", format!("{id}: raw/{rel} does not exist")));
            continue;
        }
        match sources::hash_source(&path) {
            Ok(hash) if !hash.starts_with(id.as_str()) => out.push(file_err(file, "source-changed",
                format!("raw/{rel} no longer matches {id}: raw sources are immutable"))),
            Ok(_) => {}
            Err(e) => out.push(file_err(file, "missing-source", format!("{id}: {e}"))),
        }
    }
}

/// Slugs that at least one page links to (body wikilinks + wikilink sources).
fn inbound_targets(vault: &Vault) -> HashSet<String> {
    let mut linked = HashSet::new();
    for page in &vault.pages {
        for link in &page.links {
            linked.insert(link.target.clone());
        }
        if let Meta::Valid(fm) = &page.meta {
            for src in &fm.sources {
                if let Some(slug) = links::wikilink_target(src) {
                    linked.insert(slug);
                }
            }
        }
    }
    linked
}

#[cfg(test)]
mod tests {
    use super::parse_index_range;

    #[test]
    fn parses_cell_index_tokens() {
        assert_eq!(parse_index_range("3"), Some((3, 3)));
        assert_eq!(parse_index_range("3-5"), Some((3, 5)));
        assert_eq!(parse_index_range("5-3"), Some((3, 5))); // reversed is normalised
        assert_eq!(parse_index_range("merge-loop"), None); // a hyphenated tag
        assert_eq!(parse_index_range("setup..plot"), None); // a tag range
    }
}
