//! Turning raw page bodies into clean plain text for search indexing.
//!
//! BM25 and embedding models both do better on prose than on markup: LaTeX
//! and fenced code tokenize into noise, so they are dropped outright, while
//! inline code keeps its content (backticks go — `[CLS]` and file paths are
//! search terms) and links and images are rewritten to the text a reader
//! actually sees. Regexes are compiled once via `OnceLock`, as in `links.rs`.

use regex::{Captures, Regex};
use std::sync::OnceLock;

fn inline_math_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    // Single-line only, so a `$` left open to end of line stays prose.
    // Content may hold an escaped `\$` (e.g. the `$\$$` endmarker), which is
    // never a delimiter itself.
    RE.get_or_init(|| Regex::new(r"\$(?:\\\$|[^$\n])+\$").expect("valid inline-math regex"))
}

fn inline_code_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    // Content is kept (`[CLS]`, `o200k_base` are prime search terms); only
    // the surrounding backticks go.
    RE.get_or_init(|| Regex::new(r"`([^`]*)`").expect("valid inline-code regex"))
}

fn image_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    // Keep the alt text; drop the path and any Obsidian-style `|width` hint.
    // Lazy `.*?` runs to the LAST `]` before `](`, so alt text may contain
    // `]` (a `[CLS]` token or a nested `[[wikilink]]`).
    RE.get_or_init(|| Regex::new(r"!\[(.*?)(?:\|\d+)?\]\([^)]*\)").expect("valid image regex"))
}

fn link_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    // Runs after images, whose leading `!` has already been consumed. Lazy
    // `.*?` for the same reason as the image regex: link text may hold `]`.
    RE.get_or_init(|| Regex::new(r"\[(.*?)\]\([^)]*\)").expect("valid link regex"))
}

fn wikilink_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    // [[slug]] shows the slug; [[slug|alias]] shows the alias.
    RE.get_or_init(|| Regex::new(r"\[\[([^\]|]+)(?:\|([^\]]*))?\]\]").expect("valid wikilink regex"))
}

fn emphasis_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    // Star pairs with real text between them; applied twice for nesting.
    // Underscore emphasis is left to the word-edge regexes below, which is
    // what keeps snake_case intact; `regex` has no backreferences, so marker
    // counts are not required to balance (lone `*` is stripped later anyway).
    RE.get_or_init(|| Regex::new(r"\*{1,3}([^*]+?)\*{1,3}").expect("valid emphasis regex"))
}

fn underscore_left_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    // `_` at a word's left edge is a stray emphasis marker, not snake_case.
    RE.get_or_init(|| Regex::new(r"(^|\W)_+").expect("valid underscore regex"))
}

fn underscore_right_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"_+(\W|$)").expect("valid underscore regex"))
}

fn line_marker_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    // Heading, quote, and list markers only count at the start of a line.
    RE.get_or_init(|| {
        Regex::new(r"(?m)^[ \t]*(?:#{1,6}[ \t]+|>[ \t]?|[-*+][ \t]+|\d+[.)][ \t]+)")
            .expect("valid line-marker regex")
    })
}

fn heading_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    // ATX headings require a space after the hashes (`##x` is plain text).
    RE.get_or_init(|| Regex::new(r"^(#{1,6})[ \t]+(.*)$").expect("valid heading regex"))
}

fn closing_hashes_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    // Optional CommonMark closing sequence needs a space before it: `## t ##`,
    // which keeps a title like `C#` intact.
    RE.get_or_init(|| Regex::new(r"\s#+\s*$").expect("valid closing-hashes regex"))
}

fn edge_space_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"[ \t]*\n[ \t]*").expect("valid edge-space regex"))
}

fn hspace_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"[ \t]+").expect("valid hspace regex"))
}

fn blank_run_re() -> &'static Regex {
    static RE: OnceLock<Regex> = OnceLock::new();
    RE.get_or_init(|| Regex::new(r"\n{2,}").expect("valid blank-run regex"))
}

/// Reduce a markdown body to the prose a reader sees, for indexing.
pub fn clean(body: &str) -> String {
    let body = strip_fences(body);
    let body = strip_display_math(&body);
    let body = clean_inline(&body);
    let body = line_marker_re().replace_all(&body, "");
    collapse_whitespace(&body)
}

/// Depth and cleaned text of an ATX heading line, or `None` if `line` is not
/// one. Fence state is the caller's job: only pass lines known to sit outside
/// fenced code blocks (a ``` line itself never matches, so tracking is just a
/// toggle while iterating).
pub fn heading_text(line: &str) -> Option<(usize, String)> {
    let caps = heading_re().captures(line.trim_start())?;
    let text = clean_inline(&caps[2]);
    let text = closing_hashes_re().replace(&text, "");
    Some((caps[1].len(), text.trim().to_string()))
}

/// Inline rewriting shared by [`clean`] and [`heading_text`]: drop math,
/// unwrap inline code to its content, keep the visible text of images, links,
/// and wikilinks, unwrap emphasis.
fn clean_inline(text: &str) -> String {
    let text = inline_code_re().replace_all(text, "$1");
    let text = inline_math_re().replace_all(&text, " ");
    let text = image_re().replace_all(&text, "$1");
    let text = link_re().replace_all(&text, "$1");
    let text = wikilink_re().replace_all(&text, |caps: &Captures| {
        caps.get(2).map_or_else(|| caps[1].to_string(), |m| m.as_str().to_string())
    });
    // Two passes: one unwraps the outer pair of `**a _b_ c**`, the next the inner.
    let text = emphasis_re().replace_all(&text, "$1");
    let text = emphasis_re().replace_all(&text, "$1");
    // Lone `*` left over is always markup noise; lone `_` only at word edges,
    // so snake_case identifiers in prose survive.
    let text = text.replace('*', "");
    let text = underscore_left_re().replace_all(&text, "$1");
    underscore_right_re().replace_all(&text, "$1").into_owned()
}

/// Remove fenced code blocks (``` or ~~~), fence lines included. Line-based
/// like `links::extract`; an unclosed fence swallows the rest of the body.
fn strip_fences(body: &str) -> String {
    let mut out = String::with_capacity(body.len());
    let mut in_fence = false;
    for line in body.lines() {
        let trimmed = line.trim_start();
        if trimmed.starts_with("```") || trimmed.starts_with("~~~") {
            in_fence = !in_fence;
            continue;
        }
        if !in_fence {
            out.push_str(line);
            out.push('\n');
        }
    }
    out
}

/// Remove display math. A `$$` only counts as a fence when it is one: a line
/// that is solely `$$` toggles a multi-line block, and `$$ ... $$` pairs on a
/// single line are dropped inline. A `$$` whose first `$` is escaped (`\$$`,
/// as in the `$\$$` endmarker) is inline-math content, never a fence — a regex
/// over raw `$$` pairs miscounts those and desyncs every later block.
fn strip_display_math(body: &str) -> String {
    let mut out = String::with_capacity(body.len());
    let mut in_math = false;
    for line in body.lines() {
        if line.trim() == "$$" {
            in_math = !in_math;
            continue;
        }
        if !in_math {
            out.push_str(&strip_display_math_pairs(line));
        }
        out.push('\n');
    }
    out
}

/// Drop `$$ ... $$` pairs within one line; a lone unescaped `$$` stays prose.
fn strip_display_math_pairs(line: &str) -> String {
    let mut out = String::with_capacity(line.len());
    let mut rest = line;
    while let Some(open) = find_unescaped_dd(rest) {
        let after_open = &rest[open + 2..];
        match find_unescaped_dd(after_open) {
            Some(close) => {
                out.push_str(&rest[..open]);
                out.push(' ');
                rest = &after_open[close + 2..];
            }
            None => break,
        }
    }
    out.push_str(rest);
    out
}

/// Byte index of the first `$$` not preceded by an odd run of backslashes.
fn find_unescaped_dd(s: &str) -> Option<usize> {
    let bytes = s.as_bytes();
    let mut i = 0;
    while i + 1 < bytes.len() {
        if bytes[i] == b'$' && bytes[i + 1] == b'$' {
            let backslashes = bytes[..i].iter().rev().take_while(|&&b| b == b'\\').count();
            if backslashes % 2 == 0 {
                return Some(i);
            }
            i += 2;
        } else {
            i += 1;
        }
    }
    None
}

/// Runs of spaces/tabs to one space, blank-line runs to one newline, trimmed.
fn collapse_whitespace(text: &str) -> String {
    let text = edge_space_re().replace_all(text, "\n");
    let text = hspace_re().replace_all(&text, " ");
    let text = blank_run_re().replace_all(&text, "\n");
    text.trim().to_string()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn removes_fenced_code_blocks() {
        let body = "before\n```python\nlet x = [[not-a-link]];\n```\nafter";
        assert_eq!(clean(body), "before\nafter");
        // an unclosed fence swallows the rest
        assert_eq!(clean("keep\n```\ngone"), "keep");
    }

    #[test]
    fn removes_display_math() {
        let body = "before\n$$\n\\mathbf{e}_j^\\top\\mathbf{V}\n$$\nafter";
        assert_eq!(clean(body), "before\nafter");
        assert_eq!(clean("a $$x+y$$ b"), "a b");
    }

    #[test]
    fn escaped_dollar_does_not_desync_display_math() {
        // From vault/concepts/computer-science/theory-of-computation/turing-machine.md:
        // `$\$$` is inline math holding an escaped dollar, not a display fence.
        let body = "A **multi-tape Turing machine** (MTM), or $k$-tape machine, keeps the input \
                    on a separate read-only **input tape** (bracketed by a left endmarker \
                    $\\text{¢}$ and a right endmarker $\\$$) and adds $k$ **work tapes**.\n\
                    \n\
                    $$\n\
                    M = (Q, \\Sigma, \\Gamma, \\delta)\n\
                    $$\n\
                    \n\
                    This prose must survive.";
        let cleaned = clean(body);
        assert!(!cleaned.contains("$$"), "no $$ survives: {cleaned}");
        assert!(!cleaned.contains("Sigma"), "math block dropped: {cleaned}");
        assert!(cleaned.contains("This prose must survive."), "{cleaned}");
        assert!(
            cleaned.contains("A multi-tape Turing machine (MTM), or -tape machine"),
            "{cleaned}"
        );
        // A later one-line pair is still a fence, not mis-paired with the phantom.
        assert_eq!(clean("before $\\$$ mid $$x+y$$ after"), "before mid after");
    }

    #[test]
    fn image_alt_text_may_contain_brackets() {
        // Real vault images whose alt text holds `[[wikilink]]` and `[CLS]`.
        let body = "![Two-dimensional PCA projection of skip-gram country and capital-city vectors; \
                    every country-to-capital displacement points the same way. Figure from \
                    [[word2vec-phrases-2013]].](../../../../assets/word2vec-phrases-2013/countries-pca.png)\n\
                    ![Every input position produces one output vector of size hidden (768 in BERT-base). \
                    The [CLS] position vector is highlighted.|420](../../../../assets/bert/bert-output-vector.png)";
        let cleaned = clean(body);
        assert!(!cleaned.contains("assets/"), "no asset path leaks: {cleaned}");
        assert!(!cleaned.contains("!["), "no image markup leaks: {cleaned}");
        assert!(!cleaned.contains("|420"), "width hint dropped: {cleaned}");
        assert!(cleaned.contains("[CLS]"), "{cleaned}");
        assert!(
            cleaned.contains("Every input position produces one output vector of size hidden (768 in BERT-base)."),
            "{cleaned}"
        );
        // The nested wikilink still resolves to its display text.
        assert!(
            cleaned.contains("Figure from word2vec-phrases-2013."),
            "{cleaned}"
        );
        // A lone [CLS] in prose is untouched.
        assert_eq!(clean("the [CLS] token"), "the [CLS] token");
    }

    #[test]
    fn removes_inline_math_but_keeps_inline_code_content() {
        let body = "the vector $\\mathbf{x}_i$ and `softmax` call";
        assert_eq!(clean(body), "the vector and softmax call");
    }

    #[test]
    fn inline_code_search_terms_survive_cleaning() {
        // Shaped like vault/concepts/machine-learning/large-language-models/tokenization.md
        let body = "Special tokens like `[CLS]` and `[SEP]` mark boundaries, \
                    while the `o200k_base` vocabulary ships with `tiktoken`.";
        let expected =
            "Special tokens like [CLS] and [SEP] mark boundaries, while the o200k_base vocabulary ships with tiktoken.";
        assert_eq!(clean(body), expected);
    }

    #[test]
    fn image_keeps_only_alt_text() {
        assert_eq!(clean("![a fig](../assets/x.svg)"), "a fig");
        // the Obsidian-style width hint goes with the path, not the alt
        let body = "see ![the QKV projection|500](../../../assets/attention/qkv.svg) here";
        assert_eq!(clean(body), "see the QKV projection here");
    }

    #[test]
    fn wikilinks_resolve_to_display_text() {
        assert_eq!(clean("see [[attention]] here"), "see attention here");
        assert_eq!(
            clean("see [[recurrent-neural-networks|recurrent networks]] here"),
            "see recurrent networks here"
        );
    }

    #[test]
    fn markdown_links_keep_their_text() {
        assert_eq!(
            clean("the [arXiv paper](https://arxiv.org/abs/1706.03762)"),
            "the arXiv paper"
        );
    }

    #[test]
    fn strips_line_markers_and_emphasis() {
        let body = "## Title\n\n> quoted **bold** and _italic_\n\n- one\n1. two";
        assert_eq!(clean(body), "Title\nquoted bold and italic\none\ntwo");
    }

    #[test]
    fn heading_text_parses_atx_headings() {
        assert_eq!(
            heading_text("## Queries, keys, and values"),
            Some((2, "Queries, keys, and values".to_string()))
        );
        assert_eq!(
            heading_text("### **Scaled** [[attention|attention]]"),
            Some((3, "Scaled attention".to_string()))
        );
        assert_eq!(heading_text("## Title ##"), Some((2, "Title".to_string())));
        assert_eq!(heading_text("no heading"), None);
        assert_eq!(heading_text("```rust"), None); // fence lines are not headings
    }

    #[test]
    fn cleans_a_realistic_concept_page() {
        // Shaped like vault/concepts/machine-learning/large-language-models/transformers/attention.md
        let body = "# Attention\n\
                    \n\
                    **Attention** lets a model build each output position as a weighted average of information from many input positions.\n\
                    \n\
                    ![Self-attention lets \"it\" draw on \"The animal\".|420](../../../../assets/attention/self-attention-it.png)\n\
                    \n\
                    If you know [[recurrent-neural-networks|recurrent networks]], attention reaches any position in a single step.\n\
                    \n\
                    ## Queries, keys, and values\n\
                    \n\
                    Suppose the rows of $\\mathbf{V}$ are the values $\\mathbf{v}_1,\\ldots,\\mathbf{v}_n$:\n\
                    \n\
                    $$\n\
                    \\mathbf{e}_j^\\top\\mathbf{V}=\\mathbf{v}_j^\\top.\n\
                    $$\n\
                    \n\
                    - score each key by the dot product\n\
                    - scale by $\\sqrt{d_k}$, then `softmax`\n\
                    \n\
                    ```python\n\
                    scores = q @ k.T\n\
                    ```\n";
        let expected = "Attention\n\
                        Attention lets a model build each output position as a weighted average of information from many input positions.\n\
                        Self-attention lets \"it\" draw on \"The animal\".\n\
                        If you know recurrent networks, attention reaches any position in a single step.\n\
                        Queries, keys, and values\n\
                        Suppose the rows of are the values :\n\
                        score each key by the dot product\n\
                        scale by , then softmax";
        assert_eq!(clean(body), expected);
    }
}
