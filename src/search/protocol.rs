//! The wire format between `wiki search`/`wiki index` and the `serve` daemon.
//!
//! Newline-delimited JSON over a Unix socket: one request per line, one
//! response per line. Small enough to read with `BufRead::read_line`, and
//! debuggable with `nc -U`. Kept in its own module so the client and the daemon
//! cannot drift apart.

use serde::{Deserialize, Serialize};

use super::store::{Hit, Mode, Tuning};

/// Filename of the socket inside the index directory.
pub const SOCKET_NAME: &str = "serve.sock";

/// Serializable twin of [`Mode`]. The store's enum stays free of serde so the
/// index layer owes nothing to the transport.
#[derive(Debug, Clone, Copy, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum WireMode {
    Lexical,
    Semantic,
    Hybrid,
    Regex,
}

impl From<WireMode> for Mode {
    fn from(m: WireMode) -> Mode {
        match m {
            WireMode::Lexical => Mode::Lexical,
            WireMode::Semantic => Mode::Semantic,
            WireMode::Hybrid => Mode::Hybrid,
            WireMode::Regex => Mode::Regex,
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(tag = "op", rename_all = "lowercase")]
pub enum Request {
    /// Is the daemon alive, and what did it load?
    Ping,
    /// (Re)index the vault. `rebuild` re-embeds every chunk instead of only
    /// those whose content hash changed.
    Index { rebuild: bool },
    Search {
        query: String,
        mode: WireMode,
        limit: usize,
        /// SQL-ish predicate over the metadata columns, e.g. `kind = 'paper'`.
        filter: Option<String>,
        /// Fusion knobs. Absent means the defaults, so older clients still work.
        #[serde(default)]
        tuning: WireTuning,
    },
    /// Ask the daemon to exit after replying.
    Shutdown,
}

/// Serializable twin of [`Tuning`], defaulted so the field can be omitted.
#[derive(Debug, Clone, Copy, PartialEq, Serialize, Deserialize)]
pub struct WireTuning {
    pub rrf_k: f32,
    pub candidate_factor: usize,
}

impl Default for WireTuning {
    fn default() -> WireTuning {
        let t = Tuning::default();
        WireTuning { rrf_k: t.rrf_k, candidate_factor: t.candidate_factor }
    }
}

impl From<WireTuning> for Tuning {
    fn from(w: WireTuning) -> Tuning {
        Tuning { rrf_k: w.rrf_k, candidate_factor: w.candidate_factor }
    }
}

/// A search result on the wire. Mirrors [`Hit`], which is not serde-aware.
#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
pub struct WireHit {
    pub slug: String,
    pub rel: String,
    pub title: Option<String>,
    pub heading: String,
    pub snippet: String,
    pub score: f32,
}

impl From<Hit> for WireHit {
    fn from(h: Hit) -> WireHit {
        WireHit {
            slug: h.slug,
            rel: h.rel,
            title: h.title,
            heading: h.heading,
            snippet: h.snippet,
            score: h.score,
        }
    }
}

/// What `Index` did, so the CLI can report it without guessing.
#[derive(Debug, Clone, Serialize, Deserialize, PartialEq)]
pub struct IndexReport {
    pub pages: usize,
    pub chunks: usize,
    /// Chunks embedded this run.
    pub indexed: usize,
    /// Chunks skipped because their content hash was unchanged.
    pub skipped: usize,
    /// Rows dropped because their chunk no longer exists in the vault.
    pub deleted: usize,
}

// Adjacently tagged, not internally tagged: an internal tag cannot serialize a
// newtype variant wrapping a sequence, so `Results(Vec<_>)` fails at runtime
// with "cannot serialize tagged newtype variant containing a sequence".
#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(tag = "status", content = "data", rename_all = "lowercase")]
pub enum Response {
    Pong { backend: String, model: String, dim: usize },
    /// Sent zero or more times before a final response, so a long `Index` can
    /// show progress. Clients must keep reading until they see something else.
    Progress { done: usize, total: usize, phase: String },
    Indexed(IndexReport),
    Results(Vec<WireHit>),
    ShuttingDown,
    /// The daemon caught an error; the client turns this back into a WikiError
    /// rather than the daemon dying on one bad request.
    Error { message: String },
}

#[cfg(test)]
mod tests {
    use super::*;

    /// The wire format is the contract between two processes, so round-tripping
    /// each variant is the cheapest guard against silently breaking it.
    #[test]
    fn requests_round_trip() {
        let cases = vec![
            Request::Ping,
            Request::Index { rebuild: true },
            Request::Search {
                query: "scaled dot-product attention".into(),
                mode: WireMode::Hybrid,
                limit: 5,
                filter: Some("kind = 'paper'".into()),
                tuning: WireTuning::default(),
            },
            Request::Shutdown,
        ];
        for req in cases {
            let line = serde_json::to_string(&req).unwrap();
            assert!(!line.contains('\n'), "requests must fit one line: {line}");
            let back: Request = serde_json::from_str(&line).unwrap();
            assert_eq!(format!("{req:?}"), format!("{back:?}"));
        }
    }

    #[test]
    fn responses_round_trip() {
        let hit = WireHit {
            slug: "attention".into(),
            rel: "concepts/attention.md".into(),
            title: Some("Attention".into()),
            heading: "Why scaled".into(),
            snippet: "…".into(),
            score: 1.5,
        };
        let line = serde_json::to_string(&Response::Results(vec![hit.clone()])).unwrap();
        match serde_json::from_str::<Response>(&line).unwrap() {
            Response::Results(hits) => assert_eq!(hits, vec![hit]),
            other => panic!("expected results, got {other:?}"),
        }

        let line = serde_json::to_string(&Response::Progress {
            done: 32,
            total: 1698,
            phase: "embedding".into(),
        })
        .unwrap();
        match serde_json::from_str::<Response>(&line).unwrap() {
            Response::Progress { done, total, phase } => {
                assert_eq!((done, total, phase.as_str()), (32, 1698, "embedding"));
            }
            other => panic!("expected progress, got {other:?}"),
        }

        let report = IndexReport { pages: 2, chunks: 9, indexed: 4, skipped: 5, deleted: 1 };
        let line = serde_json::to_string(&Response::Indexed(report.clone())).unwrap();
        match serde_json::from_str::<Response>(&line).unwrap() {
            Response::Indexed(back) => assert_eq!(back, report),
            other => panic!("expected indexed, got {other:?}"),
        }
    }

    #[test]
    fn wire_mode_maps_onto_store_mode() {
        assert_eq!(Mode::from(WireMode::Lexical), Mode::Lexical);
        assert_eq!(Mode::from(WireMode::Semantic), Mode::Semantic);
        assert_eq!(Mode::from(WireMode::Hybrid), Mode::Hybrid);
    }
}
