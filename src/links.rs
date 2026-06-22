//! Extracting `[[wikilinks]]` and `![](image)` references from page bodies.
//!
//! Patterns are compiled once via `OnceLock`. They're constant, so a compile
//! failure here would be a programmer bug — hence `expect`, not a `WikiError`.

use regex::Regex;
use std::sync::OnceLock;

/// An outbound reference found in a page body, with its 1-based line number.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Ref {
    pub target: String,
    pub line: usize,
}

fn wikilink_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    // [[target]], [[target|alias]], [[target#heading]] — capture `target` only.
    RE.get_or_init(|| Regex::new(r"\[\[([^\]\|#]+)(?:[#\|][^\]]*)?\]\]").expect("valid wikilink regex"))
}

fn image_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    // ![alt](path) — capture the path, trimming any optional "title".
    RE.get_or_init(|| Regex::new(r#"!\[[^\]]*\]\(\s*([^)\s]+)"#).expect("valid image regex"))
}

fn inline_code_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"`[^`]*`").expect("valid inline-code regex"))
}

/// Wikilink targets (page slugs), with line numbers. Aliases/headings stripped.
pub fn wikilinks(body: &str) -> Vec<Ref> {
    extract(body, wikilink_re())
}

/// Image reference paths, with line numbers.
pub fn images(body: &str) -> Vec<Ref> {
    extract(body, image_re())
}

/// Apply `re` line by line, skipping fenced code blocks and stripping inline
/// `code` spans first, so example syntax (e.g. a `[[wikilink]]` shown in
/// backticks) is never mistaken for a real reference.
fn extract(body: &str, re: &Regex) -> Vec<Ref> {
    let inline_code = inline_code_re();
    let mut out = Vec::new();
    let mut in_fence = false;
    for (i, raw_line) in body.lines().enumerate() {
        let trimmed = raw_line.trim_start();
        if trimmed.starts_with("```") || trimmed.starts_with("~~~") {
            in_fence = !in_fence;
            continue;
        }
        if in_fence {
            continue;
        }
        let line = inline_code.replace_all(raw_line, " ");
        for caps in re.captures_iter(&line) {
            out.push(Ref {
                target: caps[1].trim().to_string(),
                line: i + 1,
            });
        }
    }
    out
}

/// A `sources`/`raw` value can be either a `[[wikilink]]` or a plain path.
/// Returns `Some(slug)` if it is a wikilink, else `None`.
pub fn wikilink_target(value: &str) -> Option<String> {
    let v = value.trim();
    let inner = v.strip_prefix("[[")?.strip_suffix("]]")?;
    let target = inner.split(['#', '|']).next().unwrap_or(inner).trim();
    Some(target.to_string())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn extracts_wikilinks_with_lines() {
        let body = "see [[alpha]] and\n[[beta|B]] plus [[gamma#sec]]";
        let got = wikilinks(body);
        assert_eq!(got, vec![
            Ref { target: "alpha".into(), line: 1 },
            Ref { target: "beta".into(), line: 2 },
            Ref { target: "gamma".into(), line: 2 },
        ]);
    }

    #[test]
    fn extracts_image_paths() {
        let body = "![a fig](../assets/x.svg)\nno image here";
        let got = images(body);
        assert_eq!(got, vec![Ref { target: "../assets/x.svg".into(), line: 1 }]);
    }

    #[test]
    fn ignores_links_in_code_spans_and_fences() {
        let body = "real [[alpha]] here\n\
                    example in code: `[[not-a-link]]` ignored\n\
                    ```\n[[also-ignored]]\n```\n\
                    after fence [[beta]]";
        let got = wikilinks(body);
        assert_eq!(got, vec![
            Ref { target: "alpha".into(), line: 1 },
            Ref { target: "beta".into(), line: 6 },
        ]);
    }

    #[test]
    fn recognizes_wikilink_sources() {
        assert_eq!(wikilink_target("[[resnet-2015]]"), Some("resnet-2015".into()));
        assert_eq!(wikilink_target("raw/papers/x.md"), None);
    }
}
