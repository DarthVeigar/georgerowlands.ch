//! Hybrid search over the vault.
//!
//! `text` turns page bodies into clean prose; `chunk` splits that into the
//! passages actually indexed; `embed` turns passages into vectors with a local
//! model; `store` persists both text and vectors in LanceDB and ranks them.
//! `serve` holds the model and index in one process because loading the model
//! per query would cost ~28s, with `client` and `protocol` as the thin layer a
//! one-shot CLI command uses to reach it.

pub mod backend;
pub mod chunk;
pub mod client;
pub mod embed;
pub mod protocol;
pub mod serve;
pub mod store;
pub mod text;
