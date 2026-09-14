//! Splitting vault pages into passages for the search index.
//!
//! Heading structure is the vault's own outline: `##`/`###` sections are the
//! granularity a reader cites, so they are the chunk boundaries. The `#`
//! title is not a section (rehypeDropTitle drops it on the site too), and
//! headings inside code fences are code, not structure. Sections bigger than
//! `SOFT_CAP` get a second pass over paragraph boundaries with `OVERLAP`
//! shared between neighbors, so a sentence spanning a split still survives
//! whole inside some chunk.

use super::text;

/// Soft cap on chunk length in bytes. Half the corpus' sections fit under
/// this; past it, BM25 ranking blurs and embedding context windows fill with
/// off-topic prose.
const SOFT_CAP: usize = 1800;

/// Bytes shared between consecutive pieces of a split section: long enough
/// that a sentence crossing the boundary is whole in at least one piece,
/// short enough to not dominate a `SOFT_CAP` chunk.
const OVERLAP: usize = 200;

/// A cleaned section shorter than this is a heading with no prose — indexing
/// it adds noise, not recall.
const MIN_CHUNK: usize = 40;

/// One indexable passage: a page section, or a piece of an oversized one.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Chunk {
    /// Slug of the owning page.
    pub slug: String,
    /// Vault-relative path of the owning page.
    pub rel: String,
    /// Section path ("Parent > Child" for a `###` under a `##`); "" for the lead.
    pub heading: String,
    /// 0-based position within the page, for stable chunk ids.
    pub ordinal: usize,
    /// Cleaned passage text (already through `text::clean`).
    pub text: String,
}

/// Split a page body into chunks: one per `##`/`###` section, with oversized
/// sections split further on paragraph boundaries.
pub fn chunk_page(slug: &str, rel: &str, body: &str) -> Vec<Chunk> {
    let mut chunks = Vec::new();
    for (heading, raw) in sections(body) {
        let cleaned = text::clean(&raw);
        if cleaned.len() < MIN_CHUNK {
            continue;
        }
        let pieces = if cleaned.len() <= SOFT_CAP {
            vec![cleaned]
        } else {
            split_oversized(&raw)
        };
        for text in pieces {
            chunks.push(Chunk {
                slug: slug.to_string(),
                rel: rel.to_string(),
                heading: heading.clone(),
                ordinal: chunks.len(),
                text,
            });
        }
    }
    chunks
}

/// Split the raw body into (heading path, raw section body) pairs, cutting at
/// `##` and `###` headings outside code fences. The `#` title line is dropped
/// outright; content before the first `##` is the lead, headed "".
fn sections(body: &str) -> Vec<(String, String)> {
    let mut out = Vec::new();
    let mut heading = String::new();
    let mut current = String::new();
    let mut h2: Option<String> = None;
    let mut in_fence = false;
    for line in body.lines() {
        let trimmed = line.trim_start();
        if trimmed.starts_with("```") || trimmed.starts_with("~~~") {
            in_fence = !in_fence;
        } else if !in_fence {
            match text::heading_text(line) {
                Some((1, _)) => continue, // page title, not a section
                Some((2, text)) => {
                    out.push((std::mem::take(&mut heading), std::mem::take(&mut current)));
                    h2 = Some(text.clone());
                    heading = text;
                    continue;
                }
                Some((3, text)) => {
                    out.push((std::mem::take(&mut heading), std::mem::take(&mut current)));
                    heading = match &h2 {
                        Some(parent) => format!("{parent} > {text}"),
                        None => text,
                    };
                    continue;
                }
                _ => {} // deeper headings stay prose
            }
        }
        current.push_str(line);
        current.push('\n');
    }
    out.push((heading, current));
    out
}

/// Second pass for a section over `SOFT_CAP`: split the raw text on blank
/// lines, clean each paragraph, and pack the pieces under the cap.
fn split_oversized(raw: &str) -> Vec<String> {
    let mut units: Vec<String> = Vec::new();
    for para in raw_paragraphs(raw) {
        let cleaned = text::clean(&para);
        if cleaned.is_empty() {
            continue;
        }
        if cleaned.len() > SOFT_CAP {
            units.extend(split_long_paragraph(&cleaned));
        } else {
            units.push(cleaned);
        }
    }
    pack(units)
}

/// Paragraphs of the raw text: blank-line separated runs of lines.
fn raw_paragraphs(raw: &str) -> Vec<String> {
    let mut out = Vec::new();
    let mut cur = String::new();
    for line in raw.lines() {
        if line.trim().is_empty() {
            if !cur.is_empty() {
                out.push(std::mem::take(&mut cur));
            }
        } else {
            cur.push_str(line);
            cur.push('\n');
        }
    }
    if !cur.is_empty() {
        out.push(cur);
    }
    out
}

/// Greedily pack units (each already under the cap) into pieces, starting
/// each new piece with the `OVERLAP`-byte tail of the previous one.
fn pack(units: Vec<String>) -> Vec<String> {
    let mut out: Vec<String> = Vec::new();
    let mut cur = String::new();
    for unit in units {
        if cur.is_empty() {
            cur = unit;
        } else if cur.len() + 1 + unit.len() <= SOFT_CAP {
            cur.push('\n');
            cur.push_str(&unit);
        } else {
            let tail = overlap_tail(&cur).to_string();
            out.push(std::mem::take(&mut cur));
            cur = with_overlap(&tail, unit);
        }
    }
    if !cur.is_empty() {
        out.push(cur);
    }
    out
}

/// Start a new piece: `unit` prefixed by as much of the previous piece's tail
/// as fits under the cap (a near-cap unit crowds the overlap out entirely).
fn with_overlap(tail: &str, unit: String) -> String {
    let mut tail = tail;
    while !tail.is_empty() && tail.len() + 1 + unit.len() > SOFT_CAP {
        tail = match tail.find(' ') {
            Some(i) => &tail[i + 1..],
            None => "",
        };
    }
    if tail.is_empty() {
        unit
    } else {
        format!("{tail}\n{unit}")
    }
}

/// The last `OVERLAP` bytes of `piece`, nudged forward to a word boundary so
/// the overlap doesn't start mid-word.
fn overlap_tail(piece: &str) -> &str {
    if piece.len() <= OVERLAP {
        return piece;
    }
    let mut start = piece.len() - OVERLAP;
    while !piece.is_char_boundary(start) {
        start += 1;
    }
    match piece[start..].find(' ') {
        Some(i) if start + i + 1 < piece.len() => &piece[start + i + 1..],
        _ => &piece[start..],
    }
}

/// Split a paragraph that is over the cap on its own: on sentence boundaries
/// where possible, else at the last space before the cap — never mid-word.
fn split_long_paragraph(para: &str) -> Vec<String> {
    let mut units = Vec::new();
    let mut start = 0;
    let bytes = para.as_bytes();
    for (i, &b) in bytes.iter().enumerate() {
        if matches!(b, b'.' | b'!' | b'?')
            && para[i + 1..].chars().next().is_some_and(char::is_whitespace)
        {
            push_piece(&para[start..i + 1], &mut units);
            start = i + 1;
        }
    }
    push_piece(&para[start..], &mut units);
    units
}

/// Push a trimmed sentence piece, hard-splitting it if it alone exceeds the cap.
fn push_piece(piece: &str, units: &mut Vec<String>) {
    let piece = piece.trim();
    if piece.is_empty() {
        return;
    }
    if piece.len() <= SOFT_CAP {
        units.push(piece.to_string());
        return;
    }
    let mut rest = piece;
    while rest.len() > SOFT_CAP {
        let mut end = SOFT_CAP;
        while !rest.is_char_boundary(end) {
            end -= 1;
        }
        let cut = rest[..end].rfind(char::is_whitespace).unwrap_or(end);
        units.push(rest[..cut].trim_end().to_string());
        rest = rest[cut..].trim_start();
    }
    if !rest.is_empty() {
        units.push(rest.to_string());
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    /// A ~590-char paragraph of distinct words, so overlap lands on word boundaries.
    fn paragraph(tag: char) -> String {
        (0..140)
            .map(|i| format!("{tag}{i}"))
            .collect::<Vec<_>>()
            .join(" ")
    }

    #[test]
    fn lead_section_has_empty_heading() {
        let body = "The lead section prose comes before any heading at all here.\n\
                    \n\
                    ## Later\n\
                    \n\
                    Later section prose, also long enough to keep around easily.\n";
        let chunks = chunk_page("page", "concepts/page.md", body);
        assert_eq!(chunks.len(), 2);
        assert_eq!(chunks[0].heading, "");
        assert_eq!(chunks[1].heading, "Later");
    }

    #[test]
    fn h2_starts_a_chunk_and_h3_nests_as_a_path() {
        let body = "## Decoding\n\
                    \n\
                    Decoding picks the next token from the model's distribution.\n\
                    \n\
                    ### Beam search\n\
                    \n\
                    Beam search keeps the k best partial sequences at each step.\n";
        let chunks = chunk_page("decoding", "concepts/decoding.md", body);
        assert_eq!(chunks.len(), 2);
        assert_eq!(chunks[0].heading, "Decoding");
        assert_eq!(chunks[1].heading, "Decoding > Beam search");
        assert_eq!(chunks[0].ordinal, 0);
        assert_eq!(chunks[1].ordinal, 1);
    }

    #[test]
    fn hash_title_creates_no_chunk_and_no_heading() {
        assert!(chunk_page("t", "t.md", "# Just a Title\n").is_empty());
        let body = "# Title\n\nLead prose long enough to survive the minimum filter.\n";
        let chunks = chunk_page("t", "t.md", body);
        assert_eq!(chunks.len(), 1);
        assert_eq!(chunks[0].heading, "");
        assert!(!chunks[0].text.contains("Title"), "{}", chunks[0].text);
    }

    #[test]
    fn heading_inside_a_fence_is_ignored() {
        let body = "Lead paragraph with enough prose to survive the minimum length filter.\n\
                    \n\
                    ```text\n\
                    ## Not a heading\n\
                    still code\n\
                    ```\n";
        let chunks = chunk_page("f", "f.md", body);
        assert_eq!(chunks.len(), 1);
        assert_eq!(chunks[0].heading, "");
        assert!(!chunks[0].text.contains("Not a heading"), "{}", chunks[0].text);
    }

    #[test]
    fn section_under_minimum_length_is_dropped() {
        let body = "## Tiny\n\
                    \n\
                    Too short.\n\
                    \n\
                    ## Real section\n\
                    \n\
                    This section has more than forty characters of prose content.\n";
        let chunks = chunk_page("s", "s.md", body);
        assert_eq!(chunks.len(), 1);
        assert_eq!(chunks[0].heading, "Real section");
    }

    #[test]
    fn oversized_section_splits_with_overlap() {
        let body = format!(
            "## Big\n\n{}\n\n{}\n\n{}\n\n{}\n",
            paragraph('a'),
            paragraph('b'),
            paragraph('c'),
            paragraph('d')
        );
        let chunks = chunk_page("big", "big.md", &body);
        assert_eq!(chunks.len(), 2, "{chunks:#?}");
        for (i, chunk) in chunks.iter().enumerate() {
            assert_eq!(chunk.ordinal, i);
            assert_eq!(chunk.heading, "Big");
            assert!(chunk.text.len() <= SOFT_CAP, "chunk {i} over cap: {}", chunk.text.len());
        }
        // The second piece opens with the first piece's word-aligned tail.
        let head = chunks[1].text.split('\n').next().unwrap();
        assert!(!head.is_empty());
        assert!(
            chunks[0].text.ends_with(head),
            "no overlap: tail of [0] vs head of [1]"
        );
    }

    #[test]
    fn single_long_paragraph_splits_without_mid_word_cuts() {
        let para = (0..800)
            .map(|i| format!("w{i}"))
            .collect::<Vec<_>>()
            .join(" ");
        let body = format!("## Big\n\n{para}\n");
        let chunks = chunk_page("big", "big.md", &body);
        assert!(chunks.len() >= 3, "{chunks:#?}");
        for chunk in &chunks {
            assert!(chunk.text.len() <= SOFT_CAP, "over cap: {}", chunk.text.len());
            assert!(chunk.text.starts_with('w'), "mid-word cut: {}", &chunk.text[..20]);
        }
    }

    #[test]
    fn chunk_text_is_cleaned() {
        let body = "## Setup\n\
                    \n\
                    The loss $$x+y$$ uses [[cross-entropy-loss|cross-entropy]] and `softmax` here.\n";
        let chunks = chunk_page("s", "s.md", body);
        assert_eq!(chunks.len(), 1);
        assert!(!chunks[0].text.contains("$$"), "{}", chunks[0].text);
        assert!(!chunks[0].text.contains("[["), "{}", chunks[0].text);
        assert!(chunks[0].text.contains("cross-entropy"), "{}", chunks[0].text);
        assert!(chunks[0].text.contains("softmax"), "{}", chunks[0].text);
    }

    #[test]
    fn realistic_multi_section_note() {
        // Shaped like vault/concepts/machine-learning/large-language-models/transformers/attention.md
        let body = "# Attention\n\
                    \n\
                    Attention lets a model build each output position as a weighted average of information.\n\
                    \n\
                    ## Queries, keys, and values\n\
                    \n\
                    Each input position produces a query, a key, and a value vector for scoring.\n\
                    \n\
                    ### Scaled dot-product\n\
                    \n\
                    Scores are scaled by the square root of the key dimension before softmax.\n\
                    \n\
                    ## Multi-head attention\n\
                    \n\
                    Several attention heads run in parallel and their outputs are concatenated.\n";
        let chunks = chunk_page("attention", "concepts/attention.md", body);
        let headings: Vec<&str> = chunks.iter().map(|c| c.heading.as_str()).collect();
        assert_eq!(
            headings,
            vec![
                "",
                "Queries, keys, and values",
                "Queries, keys, and values > Scaled dot-product",
                "Multi-head attention"
            ]
        );
        let ordinals: Vec<usize> = chunks.iter().map(|c| c.ordinal).collect();
        assert_eq!(ordinals, vec![0, 1, 2, 3]);
    }
}
