//! The mechanical lint pass. Semantic checks (contradictions, stale claims,
//! gaps) are the agent's job; see `vault/CLAUDE.md`.

use std::collections::HashSet;
use std::fs;
use std::path::Path;

use serde::Serialize;

use crate::frontmatter::{Frontmatter, Meta, PageType};
use crate::links;
use crate::vault::{Page, Vault};

/// Allowed tags, mirroring the taxonomy in `vault/CLAUDE.md`.
const TAXONOMY: &[&str] = &[
    "architecture", "cnn", "transformer", "optimization", "training", "math",
    "linear-algebra", "probability", "generative", "diffusion", "attention",
    "embeddings", "theory", "paper", "reference",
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
    let linked = inbound_targets(vault);

    for page in &vault.pages {
        check_frontmatter(page, &mut findings);
        check_wikilinks(page, &slugs, &mut findings);
        check_images(page, &mut findings);
        check_notebooks(page, vault, &mut findings);
        check_orphan(page, &linked, &mut findings);
        if let Meta::Valid(fm) = &page.meta {
            check_tags(page, fm, &mut findings);
            check_sources(page, fm, vault, &slugs, &mut findings);
        }
    }

    Report { findings, pages: vault.pages.len() }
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
        match read_cell_tags(&file) {
            Ok(available) => {
                for tag in &emb.tags {
                    if !available.contains(tag) {
                        out.push(err(page, line, "notebook-cell",
                            format!("no cell tagged '{tag}' in notebooks/{}", emb.path)));
                    }
                }
            }
            Err(e) => out.push(err(page, line, "notebook",
                format!("could not read notebooks/{}: {e}", emb.path))),
        }
    }
}

/// The set of cell tags (`metadata.tags`) declared anywhere in a notebook.
fn read_cell_tags(file: &Path) -> Result<HashSet<String>, String> {
    let text = fs::read_to_string(file).map_err(|e| e.to_string())?;
    let json: serde_json::Value = serde_json::from_str(&text).map_err(|e| e.to_string())?;
    let mut tags = HashSet::new();
    if let Some(cells) = json.get("cells").and_then(|c| c.as_array()) {
        for cell in cells {
            if let Some(arr) = cell.pointer("/metadata/tags").and_then(|t| t.as_array()) {
                tags.extend(arr.iter().filter_map(|t| t.as_str()).map(str::to_string));
            }
        }
    }
    Ok(tags)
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

fn check_sources(page: &Page, fm: &Frontmatter, vault: &Vault, slugs: &HashSet<&str>, out: &mut Vec<Finding>) {
    // `sources` entries: either [[wikilinks]] or paths into the vault.
    for src in &fm.sources {
        match links::wikilink_target(src) {
            Some(slug) if !slugs.contains(slug.as_str()) => {
                out.push(err(page, None, "broken-source",
                    format!("source [[{slug}]] has no matching page")));
            }
            Some(_) => {}
            None => {
                if !vault.path_exists(src) {
                    out.push(err(page, None, "broken-source",
                        format!("source path not found: {src}")));
                }
            }
        }
    }
    // `raw:` is always a path relative to the vault root.
    if let Some(raw) = &fm.raw {
        if !vault.path_exists(raw) {
            out.push(err(page, None, "broken-source",
                format!("raw source not found: {raw}")));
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
