//! Parsing and the schema of YAML frontmatter.
//!
//! Frontmatter is kept as YAML (between `---` fences) so Obsidian's Properties
//! panel and Dataview keep working. We split the fence off by hand and hand the
//! inner YAML to `serde_yaml_ng`.

use serde::Deserialize;

/// The kind of page, mirroring the `type` field in the contract.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum PageType {
    Concept,
    Paper,
    Source,
    Reference,
    Index,
}

#[derive(Debug, Clone, Copy, PartialEq, Eq, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Status {
    Stub,
    Draft,
    Mature,
}

/// Required-plus-optional frontmatter fields. Missing *required* fields make
/// `serde` fail, which `lint` reports as an invalid-frontmatter finding.
#[derive(Debug, Deserialize)]
pub struct Frontmatter {
    pub title: String,
    #[serde(rename = "type")]
    pub kind: PageType,
    pub created: String,
    pub updated: String,
    #[serde(default)]
    pub tags: Vec<String>,
    pub status: Status,
    #[serde(default)]
    pub sources: Vec<String>,
    /// Kept in the vault but not published on the site.
    #[serde(default)]
    pub hidden: bool,

    // Paper-specific (optional everywhere; lint can later require them on papers).
    #[serde(default)]
    pub authors: Vec<String>,
    pub year: Option<i64>,
    pub venue: Option<String>,
    pub url: Option<String>,
    /// Path (relative to the vault root) to the immutable source in `raw/`.
    pub raw: Option<String>,
}

/// Result of looking for frontmatter on a page.
#[derive(Debug)]
pub enum Meta {
    /// No `---` fence at the top of the file.
    Missing,
    /// A fence was present but the YAML inside was invalid.
    Invalid(String),
    /// Parsed successfully.
    Valid(Box<Frontmatter>),
}

/// Split a file into `(raw_yaml, body)`. Returns `None` for the YAML part when
/// the file does not open with a `---` fence.
pub fn split(content: &str) -> (Option<&str>, &str) {
    // Must start with a `---` line.
    let rest = match content.strip_prefix("---\n").or_else(|| content.strip_prefix("---\r\n")) {
        Some(r) => r,
        None => return (None, content),
    };
    // Find the closing fence: a line that is exactly `---`.
    let mut offset = 0usize;
    for line in rest.split_inclusive('\n') {
        if line.trim_end_matches(['\n', '\r']) == "---" {
            let yaml = &rest[..offset];
            let body = &rest[offset + line.len()..];
            return (Some(yaml), body);
        }
        offset += line.len();
    }
    // Unterminated fence: treat the whole remainder as YAML, empty body.
    (Some(rest), "")
}

/// Parse the frontmatter of a file's full content into a [`Meta`].
pub fn parse(content: &str) -> Meta {
    match split(content).0 {
        None => Meta::Missing,
        Some(yaml) => match serde_yaml_ng::from_str::<Frontmatter>(yaml) {
            Ok(fm) => Meta::Valid(Box::new(fm)),
            Err(e) => Meta::Invalid(e.to_string()),
        },
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn splits_frontmatter_and_body() {
        let content = "---\ntitle: X\n---\n# Body\ntext\n";
        let (yaml, body) = split(content);
        assert_eq!(yaml, Some("title: X\n"));
        assert_eq!(body, "# Body\ntext\n");
    }

    #[test]
    fn missing_fence_is_none() {
        let (yaml, body) = split("# No frontmatter\n");
        assert!(yaml.is_none());
        assert_eq!(body, "# No frontmatter\n");
    }

    #[test]
    fn valid_frontmatter_parses() {
        let content = "---\ntitle: T\ntype: concept\ncreated: 2026-06-19\nupdated: 2026-06-19\nstatus: draft\ntags: [math]\n---\nbody";
        match parse(content) {
            Meta::Valid(fm) => {
                assert_eq!(fm.kind, PageType::Concept);
                assert_eq!(fm.status, Status::Draft);
                assert_eq!(fm.tags, vec!["math".to_string()]);
            }
            other => panic!("expected valid, got {other:?}"),
        }
    }

    #[test]
    fn missing_required_field_is_invalid() {
        // no `status`
        let content = "---\ntitle: T\ntype: concept\ncreated: 2026-06-19\nupdated: 2026-06-19\n---\nbody";
        assert!(matches!(parse(content), Meta::Invalid(_)));
    }
}
