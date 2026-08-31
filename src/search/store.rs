//! The LanceDB-backed chunk index for vault search.
//!
//! One table per embedding model (`chunks_<model>_<dim>`), because vectors
//! from different models — or different dims — are not comparable and must
//! never share a column. Embeddings are computed elsewhere (burn is not a
//! dependency here): rows arrive with their `vector` already filled in.
//! LanceDB has no upsert, so writes are delete-then-add by chunk id, and
//! incremental indexing diffs `content_hash` via [`Store::existing_hashes`].

use std::collections::{HashMap, HashSet};
use std::path::Path;
use std::sync::Arc;

use arrow::array::{
    Array, FixedSizeListArray, Float32Array, Int32Array, ListBuilder, RecordBatch, StringArray,
    StringBuilder,
};
use arrow::datatypes::{DataType, Field, Schema, SchemaRef};
use futures::TryStreamExt;
use lance_index::scalar::FullTextSearchQuery;
use lancedb::index::Index;
use lancedb::query::{ExecutableQuery, QueryBase, QueryExecutionOptions};
use lancedb::rerankers::rrf::RRFReranker;
use lancedb::{Connection, Table};

use super::chunk::Chunk;
use crate::error::{io_at, WikiError};

/// Index data lives next to the vault, gitignored, so it can be rebuilt.
/// Index directory inside the vault. Public because the daemon puts its socket
/// here too, and both sides must agree on where that is.
pub const INDEX_DIR: &str = ".wiki-index";

/// Rows below which vector search brute-forces instead of building an ANN
/// index. Scanning is O(rows x dim) and a vault is small; IVF-PQ only pays off
/// once a scan stops being instant, and costs accuracy before then.
const ANN_MIN_ROWS: usize = 50_000;

/// Table name for a model+dim pair, e.g. `chunks_qwen3_0_6b_1024`. Slugs are
/// sanitized to `[a-z0-9_]` because LanceDB table names reject punctuation.
pub fn table_name(model_slug: &str, dim: usize) -> String {
    let slug: String = model_slug
        .chars()
        .map(|c| {
            if c.is_ascii_alphanumeric() {
                c.to_ascii_lowercase()
            } else {
                '_'
            }
        })
        .collect();
    format!("chunks_{slug}_{dim}")
}

/// One indexable row: a chunk, its page metadata (for filtering/boosting),
/// and its embedding.
pub struct ChunkRow {
    pub chunk: Chunk,
    /// Hash of the cleaned text; unchanged chunks skip re-embedding.
    pub content_hash: String,
    /// "text" today; asset rows (images, notebooks) come later.
    pub modality: String,
    pub asset_path: Option<String>,
    pub title: Option<String>,
    pub kind: Option<String>,
    pub status: Option<String>,
    pub tags: Vec<String>,
    pub created: Option<String>,
    pub updated: Option<String>,
    pub year: Option<i32>,
    pub vector: Vec<f32>,
}

impl ChunkRow {
    fn id(&self) -> String {
        chunk_id(&self.chunk.slug, self.chunk.ordinal)
    }
}

/// Stable row id: `<slug>#<ordinal>`.
fn chunk_id(slug: &str, ordinal: usize) -> String {
    format!("{slug}#{ordinal}")
}

/// Which retrieval strategy [`Store::search`] uses.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Mode {
    /// BM25 over the FTS index on `text`.
    Lexical,
    /// Nearest neighbors over `vector`.
    Semantic,
    /// FTS + vector in parallel, fused with reciprocal-rank fusion.
    Hybrid,
    /// Literal regular expression over the passage text. What `grep` gave you,
    /// but scoped to indexed prose and filterable by metadata: no stemming, no
    /// ranking model, no embedding — just the pattern. Case-insensitive
    /// matching is `(?i)` in the pattern itself.
    Regex,
}

/// One search result. `score` is whatever the backend reported (BM25 score,
/// RRF relevance, or vector distance) and is 0.0 when the backend reported
/// none; only the ordering is meaningful across modes.
#[derive(Debug)]
pub struct Hit {
    pub slug: String,
    pub rel: String,
    pub title: Option<String>,
    pub heading: String,
    pub snippet: String,
    pub score: f32,
}


/// Knobs for how a search is run. Defaults match what the modes did when they
/// were hardcoded, so leaving this alone changes nothing.
#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Tuning {
    /// Reciprocal-rank-fusion constant. Small values let a top hit on one side
    /// dominate; large ones flatten the two rankings toward equal weight.
    pub rrf_k: f32,
    /// How many candidates each side of a hybrid search fetches, as a multiple
    /// of the requested limit.
    pub candidate_factor: usize,
}

impl Default for Tuning {
    fn default() -> Tuning {
        Tuning { rrf_k: 60.0, candidate_factor: 4 }
    }
}

/// A connection to the per-model chunk table under `<vault>/.wiki-index/`.
pub struct Store {
    table: Table,
    dim: usize,
    // Held so the table handle (which borrows nothing but shares the inner
    // client) cannot outlive its connection.
    _conn: Connection,
}

impl Store {
    /// Connect to the index under `vault_root`, creating the table for
    /// `model_slug`/`dim` if it does not exist yet.
    pub async fn open(
        vault_root: impl AsRef<Path>,
        model_slug: &str,
        dim: usize,
    ) -> Result<Store, WikiError> {
        let index_dir = vault_root.as_ref().join(INDEX_DIR);
        std::fs::create_dir_all(&index_dir).map_err(io_at(&index_dir))?;
        let conn = lancedb::connect(&index_dir.to_string_lossy())
            .execute()
            .await?;
        let name = table_name(model_slug, dim);
        let table = if conn.table_names().execute().await?.contains(&name) {
            conn.open_table(&name).execute().await?
        } else {
            conn.create_empty_table(&name, schema(dim)).execute().await?
        };
        Ok(Store {
            table,
            dim,
            _conn: conn,
        })
    }

    /// Insert or replace rows, keyed by chunk id (delete-then-add; LanceDB
    /// has no upsert). Returns the number of rows written.
    pub async fn upsert_chunks(&self, rows: Vec<ChunkRow>) -> Result<usize, WikiError> {
        if rows.is_empty() {
            return Ok(0);
        }
        for row in &rows {
            if row.vector.len() != self.dim {
                return Err(WikiError::Search(format!(
                    "row {} has dim {}, expected {}",
                    row.id(),
                    row.vector.len(),
                    self.dim
                )));
            }
        }
        let ids: Vec<String> = rows.iter().map(ChunkRow::id).collect();
        self.delete_ids(&ids).await?;
        let batch = rows_to_batch(schema(self.dim), &rows)?;
        self.table.add(batch).execute().await?;
        Ok(rows.len())
    }

    /// Map of chunk id -> content hash for every row in the table, so the
    /// indexer can skip chunks whose text has not changed.
    pub async fn existing_hashes(&self) -> Result<HashMap<String, String>, WikiError> {
        let batches: Vec<RecordBatch> = self.table.query().execute().await?.try_collect().await?;
        let mut out = HashMap::new();
        for batch in &batches {
            let ids = string_col(batch, "id")?;
            let hashes = string_col(batch, "content_hash")?;
            for row in 0..batch.num_rows() {
                out.insert(ids.value(row).to_string(), hashes.value(row).to_string());
            }
        }
        Ok(out)
    }

    /// Delete every row whose id is not in `live_ids` (pages removed from or
    /// re-chunked in the vault). Returns the number of rows deleted.
    pub async fn delete_missing(&self, live_ids: &HashSet<String>) -> Result<usize, WikiError> {
        let existing = self.existing_hashes().await?;
        let stale: Vec<String> = existing
            .into_keys()
            .filter(|id| !live_ids.contains(id))
            .collect();
        let n = stale.len();
        self.delete_ids(&stale).await?;
        Ok(n)
    }

    /// Create the FTS index on `text` and a vector index on `vector`.
    ///
    /// The vector index needs enough rows to train; on a small corpus that
    /// call fails, and that failure is non-fatal — LanceDB falls back to
    /// brute-force search, which is exact and fast at this scale. The FTS
    /// index, by contrast, is required for lexical search, so its errors
    /// propagate.
    pub async fn ensure_indexes(&self) -> Result<(), WikiError> {
        self.table
            .create_index(&["text"], Index::FTS(Default::default()))
            .execute()
            .await?;

        // An ANN index is a pessimisation on a small table. LanceDB builds
        // IVF-PQ, whose product quantisation stores lossy vectors and whose
        // clustering needs far more rows than a vault has to train usefully;
        // measured on 1698 chunks it reordered results badly enough to drop the
        // right passage out of the top ten. Brute force over the same table is
        // exact and takes microseconds, so only build the index once the table
        // is genuinely too large to scan.
        let rows = self.table.count_rows(None).await?;
        if rows >= ANN_MIN_ROWS {
            let _ = self
                .table
                .create_index(&["vector"], Index::Auto)
                .execute()
                .await;
        } else {
            // A table that shrank below the threshold (or was indexed by an
            // older build) keeps serving approximate results otherwise.
            for index in self.table.list_indices().await? {
                if index.columns.iter().any(|c| c == "vector") {
                    let _ = self.table.drop_index(&index.name).await;
                }
            }
        }
        Ok(())
    }

    /// Search the table. `query_vector` is required for `Semantic` and
    /// `Hybrid`; `filter` is a SQL-style predicate over the metadata columns
    /// (e.g. `kind = 'paper' AND year >= 2020`), applied via `only_if`.
    pub async fn search(
        &self,
        mode: Mode,
        query_text: &str,
        query_vector: Option<&[f32]>,
        limit: usize,
        filter: Option<&str>,
        tuning: Tuning,
    ) -> Result<Vec<Hit>, WikiError> {
        if let Mode::Regex = mode {
            return self.regex_search(query_text, limit, filter).await;
        }
        if matches!(mode, Mode::Semantic | Mode::Hybrid) {
            let v = query_vector.ok_or_else(|| {
                WikiError::Search(format!("{mode:?} search requires a query vector"))
            })?;
            if v.len() != self.dim {
                return Err(WikiError::Search(format!(
                    "query vector has dim {}, expected {}",
                    v.len(),
                    self.dim
                )));
            }
        }
        let batches: Vec<RecordBatch> = match mode {
            // Returned above; it needs neither a vector nor an index.
            Mode::Regex => unreachable!("regex is handled before this match"),
            Mode::Lexical => {
                let mut q = self
                    .table
                    .query()
                    .full_text_search(FullTextSearchQuery::new(query_text.into()))
                    .limit(limit);
                if let Some(f) = filter {
                    q = q.only_if(f);
                }
                q.execute().await?.try_collect().await?
            }
            Mode::Semantic => {
                let vector = query_vector.expect("checked above");
                let mut q = self.table.query().nearest_to(vector)?.limit(limit);
                if let Some(f) = filter {
                    q = q.only_if(f);
                }
                q.execute().await?.try_collect().await?
            }
            Mode::Hybrid => {
                let vector = query_vector.expect("checked above");
                // Fetch deeper than the caller asked for on each side: RRF can
                // only fuse what both rankings returned, and a passage strong in
                // one but mid-table in the other is exactly what hybrid is for.
                let mut q = self
                    .table
                    .query()
                    .full_text_search(FullTextSearchQuery::new(query_text.into()))
                    .limit((limit * tuning.candidate_factor).max(limit));
                if let Some(f) = filter {
                    q = q.only_if(f);
                }
                let vq = q
                    .nearest_to(vector)?
                    .rerank(Arc::new(RRFReranker::new(tuning.rrf_k)));
                vq.execute_hybrid(QueryExecutionOptions::default())
                    .await?
                    .try_collect()
                    .await?
            }
        };
        // Hybrid over-fetches per side so RRF has something to fuse; that depth
        // is an implementation detail, and the caller still asked for `limit`.
        let mut hits = batches_to_hits(&batches)?;
        hits.truncate(limit);
        Ok(hits)
    }


    /// Scan the indexed text for a regular expression.
    ///
    /// A full scan, deliberately: a vault is thousands of rows, the regex crate
    /// is linear-time, and no index can answer an arbitrary pattern anyway.
    /// Rows are ordered by how many times the pattern matched, so a passage
    /// that mentions the thing repeatedly outranks a passing reference.
    async fn regex_search(
        &self,
        pattern: &str,
        limit: usize,
        filter: Option<&str>,
    ) -> Result<Vec<Hit>, WikiError> {
        let re = regex::Regex::new(pattern)
            .map_err(|e| WikiError::Search(format!("invalid regex {pattern:?}: {e}")))?;

        let mut query = self.table.query();
        if let Some(f) = filter {
            query = query.only_if(f);
        }
        let batches: Vec<RecordBatch> = query.execute().await?.try_collect().await?;

        let mut hits = Vec::new();
        for batch in &batches {
            let slugs = string_col(batch, "slug")?;
            let rels = string_col(batch, "rel")?;
            let headings = string_col(batch, "heading")?;
            let texts = string_col(batch, "text")?;
            let titles = string_col(batch, "title")?;
            for row in 0..batch.num_rows() {
                let text = texts.value(row);
                let count = re.find_iter(text).count();
                if count == 0 {
                    continue;
                }
                hits.push(Hit {
                    slug: slugs.value(row).to_string(),
                    rel: rels.value(row).to_string(),
                    title: (!titles.is_null(row)).then(|| titles.value(row).to_string()),
                    heading: headings.value(row).to_string(),
                    snippet: text.to_string(),
                    score: count as f32,
                });
            }
        }
        hits.sort_by(|a, b| b.score.total_cmp(&a.score));
        hits.truncate(limit);
        Ok(hits)
    }

    async fn delete_ids(&self, ids: &[String]) -> Result<(), WikiError> {
        if ids.is_empty() {
            return Ok(());
        }
        let list = ids
            .iter()
            .map(|id| format!("'{}'", id.replace('\'', "''")))
            .collect::<Vec<_>>()
            .join(",");
        self.table.delete(&format!("id IN ({list})")).await?;
        Ok(())
    }
}

/// The Arrow schema of the chunk table: one row per chunk, frontmatter fields
/// nullable so metadata-poor pages still index.
fn schema(dim: usize) -> SchemaRef {
    let vector_item = Arc::new(Field::new("item", DataType::Float32, true));
    let tag_item = Arc::new(Field::new("item", DataType::Utf8, true));
    Arc::new(Schema::new(vec![
        Field::new("id", DataType::Utf8, false),
        Field::new("slug", DataType::Utf8, false),
        Field::new("rel", DataType::Utf8, false),
        Field::new("heading", DataType::Utf8, false),
        Field::new("text", DataType::Utf8, false),
        Field::new("content_hash", DataType::Utf8, false),
        Field::new("modality", DataType::Utf8, false),
        Field::new("asset_path", DataType::Utf8, true),
        Field::new("title", DataType::Utf8, true),
        Field::new("kind", DataType::Utf8, true),
        Field::new("status", DataType::Utf8, true),
        Field::new("tags", DataType::List(tag_item), false),
        Field::new("created", DataType::Utf8, true),
        Field::new("updated", DataType::Utf8, true),
        Field::new("year", DataType::Int32, true),
        Field::new(
            "vector",
            DataType::FixedSizeList(vector_item, dim as i32),
            false,
        ),
    ]))
}

fn rows_to_batch(schema: SchemaRef, rows: &[ChunkRow]) -> Result<RecordBatch, WikiError> {
    let strings = |f: fn(&ChunkRow) -> String| StringArray::from(rows.iter().map(f).collect::<Vec<_>>());
    let opt_strings = |f: fn(&ChunkRow) -> Option<&str>| {
        StringArray::from(rows.iter().map(f).collect::<Vec<_>>())
    };
    let mut tags = ListBuilder::new(StringBuilder::new());
    for row in rows {
        for tag in &row.tags {
            tags.values().append_value(tag);
        }
        tags.append(true);
    }
    let flat: Vec<f32> = rows.iter().flat_map(|r| r.vector.iter().copied()).collect();
    let vectors = FixedSizeListArray::new(
        Arc::new(Field::new("item", DataType::Float32, true)),
        rows.first().map_or(0, |r| r.vector.len()) as i32,
        Arc::new(Float32Array::from(flat)),
        None,
    );
    RecordBatch::try_new(
        schema,
        vec![
            Arc::new(strings(|r| r.id())),
            Arc::new(strings(|r| r.chunk.slug.clone())),
            Arc::new(strings(|r| r.chunk.rel.clone())),
            Arc::new(strings(|r| r.chunk.heading.clone())),
            Arc::new(strings(|r| r.chunk.text.clone())),
            Arc::new(strings(|r| r.content_hash.clone())),
            Arc::new(strings(|r| r.modality.clone())),
            Arc::new(opt_strings(|r| r.asset_path.as_deref())),
            Arc::new(opt_strings(|r| r.title.as_deref())),
            Arc::new(opt_strings(|r| r.kind.as_deref())),
            Arc::new(opt_strings(|r| r.status.as_deref())),
            Arc::new(tags.finish()),
            Arc::new(opt_strings(|r| r.created.as_deref())),
            Arc::new(opt_strings(|r| r.updated.as_deref())),
            Arc::new(Int32Array::from(
                rows.iter().map(|r| r.year).collect::<Vec<_>>(),
            )),
            Arc::new(vectors),
        ],
    )
    .map_err(WikiError::from)
}

fn string_col<'a>(batch: &'a RecordBatch, name: &str) -> Result<&'a StringArray, WikiError> {
    batch
        .column_by_name(name)
        .and_then(|c| c.as_any().downcast_ref::<StringArray>())
        .ok_or_else(|| WikiError::Search(format!("missing or mistyped column `{name}`")))
}

fn batches_to_hits(batches: &[RecordBatch]) -> Result<Vec<Hit>, WikiError> {
    let mut hits = Vec::new();
    for batch in batches {
        let slugs = string_col(batch, "slug")?;
        let rels = string_col(batch, "rel")?;
        let headings = string_col(batch, "heading")?;
        let texts = string_col(batch, "text")?;
        let titles = string_col(batch, "title")?;
        // Scores: hybrid carries `_relevance_score`, lexical `_score`, vector
        // `_distance`; any may be absent depending on the query path.
        let scores = ["_relevance_score", "_score", "_distance"]
            .iter()
            .find_map(|name| {
                batch
                    .column_by_name(name)
                    .and_then(|c| c.as_any().downcast_ref::<Float32Array>())
            });
        for row in 0..batch.num_rows() {
            hits.push(Hit {
                slug: slugs.value(row).to_string(),
                rel: rels.value(row).to_string(),
                title: if titles.is_null(row) {
                    None
                } else {
                    Some(titles.value(row).to_string())
                },
                heading: headings.value(row).to_string(),
                snippet: texts.value(row).to_string(),
                score: scores.map_or(0.0, |s| s.value(row)),
            });
        }
    }
    Ok(hits)
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::path::PathBuf;

    /// Tiny dim keeps index setup and brute-force search fast in tests.
    const DIM: usize = 4;

    fn temp_vault(name: &str) -> PathBuf {
        let dir = std::env::temp_dir().join(format!("wiki-store-test-{}-{name}", std::process::id()));
        let _ = std::fs::remove_dir_all(&dir);
        std::fs::create_dir_all(&dir).unwrap();
        dir
    }

    fn row(slug: &str, ordinal: usize, text: &str, vector: Vec<f32>) -> ChunkRow {
        ChunkRow {
            chunk: Chunk {
                slug: slug.to_string(),
                rel: format!("concepts/{slug}.md"),
                heading: "Section".to_string(),
                ordinal,
                text: text.to_string(),
            },
            content_hash: format!("hash-{slug}-{ordinal}"),
            modality: "text".to_string(),
            asset_path: None,
            title: Some(format!("Title {slug}")),
            kind: Some("concept".to_string()),
            status: Some("draft".to_string()),
            tags: vec!["ml".to_string()],
            created: Some("2026-07-01".to_string()),
            updated: Some("2026-07-30".to_string()),
            year: None,
            vector,
        }
    }

    #[test]
    fn table_name_sanitizes_model_slug() {
        assert_eq!(table_name("qwen3-0.6b", 1024), "chunks_qwen3_0_6b_1024");
        assert_eq!(table_name("BGE/Small", 384), "chunks_bge_small_384");
    }

    #[tokio::test]
    async fn open_upsert_and_existing_hashes() {
        let dir = temp_vault("upsert");
        let store = Store::open(&dir, "test-model", DIM).await.unwrap();
        let rows = vec![
            row("alpha", 0, "First chunk of alpha.", vec![1.0, 0.0, 0.0, 0.0]),
            row("beta", 0, "First chunk of beta.", vec![0.0, 1.0, 0.0, 0.0]),
        ];
        assert_eq!(store.upsert_chunks(rows).await.unwrap(), 2);

        let hashes = store.existing_hashes().await.unwrap();
        assert_eq!(hashes.len(), 2);
        assert_eq!(hashes["alpha#0"], "hash-alpha-0");

        // Re-upserting the same id replaces the row rather than duplicating.
        let mut changed = row("alpha", 0, "Alpha rewritten.", vec![1.0, 0.0, 0.0, 0.0]);
        changed.content_hash = "hash-alpha-0-v2".to_string();
        store.upsert_chunks(vec![changed]).await.unwrap();
        let hashes = store.existing_hashes().await.unwrap();
        assert_eq!(hashes.len(), 2);
        assert_eq!(hashes["alpha#0"], "hash-alpha-0-v2");

        // Reopening the same vault sees the same table and rows.
        let reopened = Store::open(&dir, "test-model", DIM).await.unwrap();
        assert_eq!(reopened.existing_hashes().await.unwrap().len(), 2);
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[tokio::test]
    async fn delete_missing_drops_removed_ids() {
        let dir = temp_vault("delete");
        let store = Store::open(&dir, "test-model", DIM).await.unwrap();
        store
            .upsert_chunks(vec![
                row("alpha", 0, "Alpha lives.", vec![1.0, 0.0, 0.0, 0.0]),
                row("beta", 0, "Beta goes away.", vec![0.0, 1.0, 0.0, 0.0]),
            ])
            .await
            .unwrap();

        let live: HashSet<String> = ["alpha#0".to_string()].into_iter().collect();
        assert_eq!(store.delete_missing(&live).await.unwrap(), 1);
        let hashes = store.existing_hashes().await.unwrap();
        assert!(hashes.contains_key("alpha#0"));
        assert!(!hashes.contains_key("beta#0"));
        assert_eq!(store.delete_missing(&live).await.unwrap(), 0);
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[tokio::test]
    async fn lexical_search_finds_distinctive_word() {
        let dir = temp_vault("lexical");
        let store = Store::open(&dir, "test-model", DIM).await.unwrap();
        store
            .upsert_chunks(vec![
                row("alpha", 0, "The zyzzyva beetle eats palm leaves.", vec![1.0; DIM]),
                row("beta", 0, "Transformers attend over token sequences.", vec![1.0; DIM]),
            ])
            .await
            .unwrap();
        store.ensure_indexes().await.unwrap();

        let hits = store
            .search(Mode::Lexical, "zyzzyva", None, 10, None, Tuning::default())
            .await
            .unwrap();
        assert!(!hits.is_empty());
        assert_eq!(hits[0].slug, "alpha");
        assert!(hits[0].snippet.contains("zyzzyva"));
        assert_eq!(hits[0].title.as_deref(), Some("Title alpha"));
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[tokio::test]
    async fn semantic_search_returns_nearest_row() {
        let dir = temp_vault("semantic");
        let store = Store::open(&dir, "test-model", DIM).await.unwrap();
        store
            .upsert_chunks(vec![
                row("alpha", 0, "Near the query.", vec![1.0, 0.0, 0.0, 0.0]),
                row("beta", 0, "Far from the query.", vec![0.0, 1.0, 0.0, 0.0]),
            ])
            .await
            .unwrap();

        let query = [0.9, 0.1, 0.0, 0.0];
        let hits = store
            .search(Mode::Semantic, "", Some(&query), 2, None, Tuning::default())
            .await
            .unwrap();
        assert_eq!(hits.len(), 2);
        assert_eq!(hits[0].slug, "alpha");

        // Semantic search without a vector is a caller bug, reported as such.
        assert!(matches!(
            store.search(Mode::Semantic, "", None, 2, None, Tuning::default()).await,
            Err(WikiError::Search(_))
        ));
        let _ = std::fs::remove_dir_all(&dir);
    }

    #[tokio::test]
    async fn hybrid_search_returns_results() {
        let dir = temp_vault("hybrid");
        let store = Store::open(&dir, "test-model", DIM).await.unwrap();
        store
            .upsert_chunks(vec![
                row("alpha", 0, "Quantization shrinks model weights.", vec![1.0, 0.0, 0.0, 0.0]),
                row("beta", 0, "Tokenizers split text into pieces.", vec![0.0, 1.0, 0.0, 0.0]),
            ])
            .await
            .unwrap();
        store.ensure_indexes().await.unwrap();

        let query = [1.0, 0.0, 0.0, 0.0];
        let hits = store
            .search(Mode::Hybrid, "quantization", Some(&query), 10, None, Tuning::default())
            .await
            .unwrap();
        assert!(!hits.is_empty());
        assert!(hits.iter().any(|h| h.slug == "alpha"), "{hits:?}");
        let _ = std::fs::remove_dir_all(&dir);
    }

    /// Regex is the "grep, but structured" mode: literal matching, ranked by
    /// how often the pattern hits, and no model or index involved.
    #[tokio::test]
    async fn regex_matches_literally_and_ranks_by_count() {
        let dir = temp_vault("regex");
        let store = Store::open(&dir, "test-model", DIM).await.unwrap();
        store
            .upsert_chunks(vec![
                row("many", 0, "LoRA and LoRA and LoRA again.", vec![1.0, 0.0, 0.0, 0.0]),
                row("once", 0, "LoRA appears a single time.", vec![0.0, 1.0, 0.0, 0.0]),
                row("none", 0, "Nothing relevant at all.", vec![0.0, 0.0, 1.0, 0.0]),
            ])
            .await
            .unwrap();

        let hits = store
            .search(Mode::Regex, "LoRA", None, 10, None, Tuning::default())
            .await
            .unwrap();
        assert_eq!(hits.len(), 2, "only matching rows: {hits:?}");
        assert_eq!(hits[0].slug, "many", "more matches should rank first");
        assert_eq!(hits[0].score, 3.0);

        // Case sensitivity is the pattern's business, as in grep.
        let none = store
            .search(Mode::Regex, "lora", None, 10, None, Tuning::default())
            .await
            .unwrap();
        assert!(none.is_empty(), "case-sensitive by default: {none:?}");
        let insensitive = store
            .search(Mode::Regex, "(?i)lora", None, 10, None, Tuning::default())
            .await
            .unwrap();
        assert_eq!(insensitive.len(), 2);

        // A bad pattern is an error, not a panic.
        assert!(store
            .search(Mode::Regex, "foo[", None, 10, None, Tuning::default())
            .await
            .is_err());
        let _ = std::fs::remove_dir_all(&dir);
    }

    /// Hybrid fetches deeper than asked so RRF has candidates to fuse. That
    /// depth is internal: asking for one result must return at most one, at any
    /// candidate factor.
    #[tokio::test]
    async fn hybrid_respects_the_requested_limit() {
        let dir = temp_vault("hybrid-limit");
        let store = Store::open(&dir, "test-model", DIM).await.unwrap();
        store
            .upsert_chunks(vec![
                row("alpha", 0, "Quantization shrinks model weights.", vec![1.0, 0.0, 0.0, 0.0]),
                row("beta", 0, "Quantization also speeds up inference.", vec![0.9, 0.1, 0.0, 0.0]),
                row("gamma", 0, "Quantization has tradeoffs.", vec![0.8, 0.2, 0.0, 0.0]),
            ])
            .await
            .unwrap();
        store.ensure_indexes().await.unwrap();

        let query = [1.0, 0.0, 0.0, 0.0];
        for candidate_factor in [1, 8] {
            let tuning = Tuning { rrf_k: 60.0, candidate_factor };
            let hits = store
                .search(Mode::Hybrid, "quantization", Some(&query), 1, None, tuning)
                .await
                .unwrap();
            assert!(hits.len() <= 1, "factor {candidate_factor} leaked {} hits", hits.len());
        }
        let _ = std::fs::remove_dir_all(&dir);
    }
}
