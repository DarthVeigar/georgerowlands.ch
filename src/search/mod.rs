//! Full-text search over the vault. `text` turns page bodies into the clean
//! prose that BM25 and embedding indexes consume; `chunk` splits that prose
//! into the passages actually indexed; `embed` turns passages into Qwen3
//! embedding vectors; `store` persists those chunks and their embeddings in
//! a LanceDB index.

pub mod chunk;
pub mod embed;
pub mod store;
pub mod text;
