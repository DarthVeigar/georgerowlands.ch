//! Full-text search over the vault. `text` turns page bodies into the clean
//! prose that BM25 and embedding indexes consume; `chunk` splits that prose
//! into the passages actually indexed.

pub mod chunk;
pub mod text;
