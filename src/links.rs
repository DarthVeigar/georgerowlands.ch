//! Extracting `[[wikilinks]]` and `![](image)` references from page bodies.
//!
//! Patterns are compiled once via `OnceLock`. They're constant, so a compile
//! failure here would be a programmer bug, hence `expect`, not a `WikiError`.

use regex::Regex;
use std::sync::OnceLock;

/// An outbound reference found in a page body, with its 1-based line number.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Ref {
    pub target: String,
    pub line: usize,
}

/// A ```notebook embed directive: which notebook, which cell tags, and where.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct NotebookRef {
    /// Path relative to the `notebooks/` workspace, e.g. `byte-pair-encoding/explore.ipynb`.
    pub path: String,
    /// Requested cell tags (the `cells:` line).
    pub tags: Vec<String>,
    /// Prerequisite code-cell tags for a live cell (the optional `setup:` line).
    pub setup_tags: Vec<String>,
    /// 1-based line of the opening fence.
    pub line: usize,
}

fn wikilink_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    // [[target]], [[target|alias]], [[target#heading]]: capture `target` only.
    RE.get_or_init(|| Regex::new(r"\[\[([^\]\|#]+)(?:[#\|][^\]]*)?\]\]").expect("valid wikilink regex"))
}

fn image_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    // ![alt](path): capture the path, trimming any optional "title".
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

/// If `trimmed` (already left-trimmed) opens a fenced block, return
/// `(fence_char, fence_len, info_string)`.
fn fence_open(trimmed: &str) -> Option<(char, usize, &str)> {
    let ch = trimmed.chars().next()?;
    if ch != '`' && ch != '~' {
        return None;
    }
    let len = trimmed.chars().take_while(|&c| c == ch).count();
    if len < 3 {
        return None;
    }
    Some((ch, len, &trimmed[len..])) // ` and ~ are 1 byte, so len bytes == len chars
}

/// Is `trimmed` a closing fence for `ch`, at least `len` long?
fn is_fence_close(trimmed: &str, ch: char, len: usize) -> bool {
    let run = trimmed.chars().take_while(|&c| c == ch).count();
    run >= len && trimmed.chars().skip(run).all(char::is_whitespace)
}

/// Notebook embed directives, scanned fence-aware so longer outer fences (e.g. a ````
/// example block showing the syntax) correctly contain shorter inner fences.
pub fn notebook_embeds(body: &str) -> Vec<NotebookRef> {
    let lines: Vec<&str> = body.lines().collect();
    let mut out = Vec::new();
    let mut i = 0;
    while i < lines.len() {
        let Some((ch, len, info)) = fence_open(lines[i].trim_start()) else {
            i += 1;
            continue;
        };
        let info = info.trim();
        let is_notebook = info == "notebook" || info.starts_with("notebook ") || info.starts_with("notebook\t");
        // collect this fence's body (every directive or ordinary fence ends the same way)
        let mut j = i + 1;
        let mut tags = Vec::new();
        let mut setup_tags = Vec::new();
        while j < lines.len() && !is_fence_close(lines[j].trim_start(), ch, len) {
            if is_notebook {
                if let Some(rest) = lines[j].trim_start().strip_prefix("cells:") {
                    tags.extend(
                        rest.split([',', ' ', '\t'])
                            .filter(|s| !s.is_empty())
                        .map(str::to_string),
                    );
                }
                if let Some(rest) = lines[j].trim_start().strip_prefix("setup:") {
                    setup_tags.extend(
                        rest.split([',', ' ', '\t'])
                            .filter(|s| !s.is_empty())
                            .map(str::to_string),
                    );
                }
            }
            j += 1;
        }
        if is_notebook {
            out.push(NotebookRef {
                path: info["notebook".len()..].trim().to_string(),
                tags,
                setup_tags,
                line: i + 1,
            });
        }
        i = j + 1; // resume after the closing fence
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

    #[test]
    fn extracts_notebook_embeds() {
        let body = "intro\n\
                    ```notebook bpe/explore.ipynb\n\
                    cells: merge-loop, vocab-growth\n\
                    ```\n\
                    after";
        let got = notebook_embeds(body);
        assert_eq!(got, vec![NotebookRef {
            path: "bpe/explore.ipynb".into(),
            tags: vec!["merge-loop".into(), "vocab-growth".into()],
            setup_tags: vec![],
            line: 2,
        }]);
    }

    #[test]
    fn notebook_embed_keeps_index_and_range_tokens() {
        let body = "```notebook n.ipynb\ncells: 2, 3-5, setup..plot, merge-loop\n```";
        let got = notebook_embeds(body);
        assert_eq!(got[0].tags, vec!["2", "3-5", "setup..plot", "merge-loop"]);
    }

    #[test]
    fn notebook_embed_extracts_setup_tags() {
        let body = "```notebook n.ipynb\n\
                    cells: widget\n\
                    setup: corpus, implementation\n\
                    interactive\n\
                    ```";
        let got = notebook_embeds(body);
        assert_eq!(got[0].tags, vec!["widget"]);
        assert_eq!(got[0].setup_tags, vec!["corpus", "implementation"]);
    }

    #[test]
    fn notebook_directive_inside_longer_fence_is_not_an_embed() {
        // a ```` block showing the syntax must not be picked up as a real embed
        let body = "````text\n\
                    ```notebook bpe/explore.ipynb\n\
                    cells: merge-loop\n\
                    ```\n\
                    ````\n\
                    ```notebook real/n.ipynb\n\
                    cells: a\n\
                    ```";
        let got = notebook_embeds(body);
        assert_eq!(got, vec![NotebookRef {
            path: "real/n.ipynb".into(),
            tags: vec!["a".into()],
            setup_tags: vec![],
            line: 6,
        }]);
    }
}
