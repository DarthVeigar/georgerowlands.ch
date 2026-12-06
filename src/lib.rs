//! Library core for the `wiki` tooling.
//!
//! Everything mechanical lives here so the same API backs the CLI today and a
//! thin MCP server later, without a rewrite. See `vault/CLAUDE.md` for the
//! split of labor between this tooling and the agent.

pub mod error;
pub mod fetch;
pub mod frontmatter;
pub mod lint;
pub mod links;
/// Hybrid vault search. Behind a feature flag: it pulls in LanceDB and a local
/// embedding model, which `lint` and `fetch` have no reason to build.
#[cfg(feature = "search")]
pub mod search;
pub mod sources;
pub mod vault;

pub use error::WikiError;
pub use vault::Vault;
