//! Text embeddings with Qwen3-Embedding-0.6B running locally on burn.
//!
//! build.rs converts the model's ONNX graph into the generated Burn module
//! below at compile time, so inference needs no ONNX runtime, Python, or
//! network (the tokenizer download is cached by hf-hub after the first run).
//! Loading the 2.2GB weights takes seconds, so an [`Embedder`] is built once
//! and reused — it is what a future `serve` daemon will hold.
//!
//! Queries and documents are embedded asymmetrically on purpose: queries get
//! the instruction prefix from the model card, documents go in raw. The model
//! was trained that way, and mixing the two conventions in one index degrades
//! retrieval more than using neither.

use burn::tensor::backend::BackendTypes;
use burn::{Dispatch, DispatchDevice};
use burn::tensor::{Int, Tensor, TensorData};
use hf_hub::HFClientSync;
use tokenizers::Tokenizer;

use crate::error::WikiError;

// Generated code; it offers constructors we don't use (e.g. from_bytes).
#[allow(dead_code)]
mod model {
    // The generated code is no_std-flavoured and refers to `alloc::vec::Vec`;
    // without this binding the build fails with "unresolved module `alloc`".
    extern crate alloc;
    include!(concat!(env!("OUT_DIR"), "/model/qwen3-fp32mask.rs"));
}

/// `Dispatch` resolves its device at runtime rather than at compile time, so
/// one binary uses the GPU where there is one and the CPU where there is not.
/// `DispatchDevice::default()` prefers CUDA, then Metal, and falls back to a
/// CPU backend; [`super::backend`] reports what it actually picked.
type B = Dispatch;

/// Embedding width of Qwen3-Embedding-0.6B; the index table is sized by it.
pub const DIM: usize = 1024;

/// One source of truth for the index table name (`store::table_name`).
pub const MODEL_SLUG: &str = "qwen3-0.6b";

/// Texts per forward pass. Activation memory scales with batch × longest
/// sequence, and a vault can be thousands of chunks, so keep this modest.
const BATCH_SIZE: usize = 8;

/// A loaded model + tokenizer, ready to embed. Construction is expensive
/// (weight load), embedding is cheap by comparison.
pub struct Embedder {
    model: model::Model<B>,
    tokenizer: Tokenizer,
    device: <B as BackendTypes>::Device,
}

impl Embedder {
    /// Which device this embedder actually resolved to, for reporting.
    pub fn device_name(&self) -> &'static str {
        device_name(&self.device)
    }

    /// Load the weights compiled into `OUT_DIR` by build.rs and fetch
    /// `tokenizer.json` from the Qwen repo (cached by hf-hub after first use).
    /// Load on whichever device burn prefers. See [`Embedder::load_on`] to force one.
    pub fn load() -> Result<Embedder, WikiError> {
        Embedder::load_on(super::backend::Device::Auto)
    }

    /// Load on a specific device. Forcing CPU is the escape hatch when a GPU
    /// backend has a gap — burn's accelerated backends are younger than its
    /// ndarray one, and a model can load on one and fail on another.
    pub fn load_on(choice: super::backend::Device) -> Result<Embedder, WikiError> {
        let device = choice.resolve();
        let model = model::Model::from_file(
            concat!(env!("OUT_DIR"), "/model/qwen3-fp32mask.bpk"),
            &device,
        );
        let client = HFClientSync::new()
            .map_err(|e| WikiError::Embed(format!("cannot create hf-hub client: {e}")))?;
        let tokenizer_path = client
            .model("Qwen", "Qwen3-Embedding-0.6B")
            .download_file()
            .filename("tokenizer.json")
            .send()
            .map_err(|e| WikiError::Embed(format!("cannot download tokenizer.json: {e}")))?;
        let tokenizer = Tokenizer::from_file(&tokenizer_path)?;
        Ok(Embedder {
            model,
            tokenizer,
            device,
        })
    }

    /// Embed vault chunks. Texts go in raw — the instruction prefix is for
    /// queries only.
    ///
    /// Batches are formed from *length-sorted* sequences, not vault order. Every
    /// sequence in a batch is padded to the longest one in it, so mixing a
    /// 40-token chunk with a 450-token chunk makes the short one cost as much as
    /// the long one. Grouping similar lengths together removes most of that
    /// waste; the original order is restored before returning, so callers see no
    /// difference.
    pub fn embed_documents(&self, texts: &[String]) -> Result<Vec<Vec<f32>>, WikiError> {
        // Tokenize once, up front: the token count is what decides the batching,
        // and re-tokenizing per batch would just repeat the work.
        let mut seqs: Vec<(usize, Vec<i64>)> = Vec::with_capacity(texts.len());
        for (i, text) in texts.iter().enumerate() {
            seqs.push((i, self.tokenize(text)?));
        }
        seqs.sort_by_key(|(_, ids)| ids.len());

        let mut out: Vec<Option<Vec<f32>>> = (0..texts.len()).map(|_| None).collect();
        for batch in seqs.chunks(BATCH_SIZE) {
            let ids: Vec<Vec<i64>> = batch.iter().map(|(_, ids)| ids.clone()).collect();
            for ((original, _), vector) in batch.iter().zip(self.embed_ids(&ids)?) {
                out[*original] = Some(vector);
            }
        }
        Ok(out.into_iter().map(|v| v.expect("every input embedded")).collect())
    }

    /// Embed a search query, with the instruction prefix the model card
    /// specifies for the retrieval task.
    pub fn embed_query(&self, query: &str) -> Result<Vec<f32>, WikiError> {
        Ok(self.embed_batch(&[query_text(query)])?.remove(0))
    }

    fn tokenize(&self, text: &str) -> Result<Vec<i64>, WikiError> {
        let encoding = self.tokenizer.encode(text, true)?;
        Ok(encoding.get_ids().iter().map(|&id| i64::from(id)).collect())
    }

    fn embed_batch(&self, texts: &[String]) -> Result<Vec<Vec<f32>>, WikiError> {
        let mut seqs = Vec::with_capacity(texts.len());
        for text in texts {
            seqs.push(self.tokenize(text)?);
        }
        self.embed_ids(&seqs)
    }

    /// Forward one already-tokenized batch.
    fn embed_ids(&self, seqs: &[Vec<i64>]) -> Result<Vec<Vec<f32>>, WikiError> {
        let (ids, mask, batch, seq) = pad_batch(seqs);
        let input_ids =
            Tensor::<B, 2, Int>::from_data(TensorData::new(ids, [batch, seq]), &self.device);
        let additive = additive_mask(&mask, batch, seq);
        let attention_mask = Tensor::<B, 4>::from_data(
            TensorData::new(additive, [batch, 1, seq, seq]),
            &self.device,
        );
        let hidden = self.model.forward(input_ids, attention_mask);
        Ok(pool_and_normalize(hidden, &mask))
    }
}

/// The instruction form from the model card. Kept as a function (not inline
/// at the call site) so the query/document asymmetry is testable without
/// loading the model.
fn query_text(query: &str) -> String {
    format!(
        "Instruct: Given a search query, retrieve relevant passages that answer the query\nQuery: {query}"
    )
}

/// Right-pad ragged id sequences to the longest in the batch, building the
/// attention mask (1 = real token). The model has no pad-token handling of
/// its own; the mask is what keeps padding out of attention and pooling.
/// Returns (ids, mask, batch, seq), ids/mask row-major.
fn pad_batch(seqs: &[Vec<i64>]) -> (Vec<i64>, Vec<i64>, usize, usize) {
    let batch = seqs.len();
    let seq = seqs.iter().map(Vec::len).max().unwrap_or(0);
    let mut ids = vec![0i64; batch * seq];
    let mut mask = vec![0i64; batch * seq];
    for (row, s) in seqs.iter().enumerate() {
        ids[row * seq..row * seq + s.len()].copy_from_slice(s);
        mask[row * seq..row * seq + s.len()].fill(1);
    }
    (ids, mask, batch, seq)
}


/// Build the additive attention mask the model expects: `[batch, 1, seq, seq]`,
/// 0.0 where a query position may attend to a key position and a large negative
/// where it may not.
///
/// The model takes this ready-made rather than deriving it from an int mask.
/// Deriving it in-graph is what forced boolean ops into the exported ONNX, and
/// burn's accelerated backends cannot run those — so the decision moved here,
/// where it costs a few lines and no tensor ops.
///
/// Two things are masked: future positions (this is a causal model) and padding.
fn additive_mask(mask: &[i64], batch: usize, seq: usize) -> Vec<f32> {
    // Not f32::NEG_INFINITY: softmax over an all-masked row would produce NaN,
    // and a large finite penalty is what the reference implementations use.
    const MASKED: f32 = -3.4e38;
    let mut out = vec![0f32; batch * seq * seq];
    for b in 0..batch {
        for q in 0..seq {
            for k in 0..seq {
                let padded = mask[b * seq + k] == 0;
                let future = k > q;
                if padded || future {
                    out[b * seq * seq + q * seq + k] = MASKED;
                }
            }
        }
    }
    out
}

/// Last-token pooling + L2 normalisation, per the model card: each row's
/// vector is the hidden state at its final *real* token (right padding makes
/// the literal last column wrong), scaled to unit length so cosine similarity
/// is a dot product downstream.
fn pool_and_normalize(hidden: Tensor<B, 3>, mask: &[i64]) -> Vec<Vec<f32>> {
    let [batch, seq, _] = hidden.dims();
    (0..batch)
        .map(|row| {
            let last = mask[row * seq..(row + 1) * seq].iter().sum::<i64>() as usize - 1;
            let pooled = hidden
                .clone()
                .slice([row..row + 1, last..last + 1, 0..DIM])
                .reshape([DIM]);
            let norm = pooled.clone().powf_scalar(2.0).sum().sqrt();
            (pooled / norm)
                .into_data()
                .to_vec::<f32>()
                .expect("pooled vector is f32")
        })
        .collect()
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn queries_get_the_instruction_prefix() {
        let q = query_text("what is attention");
        assert_eq!(
            q,
            "Instruct: Given a search query, retrieve relevant passages that answer the query\nQuery: what is attention"
        );
    }

    #[test]
    fn padding_right_pads_and_marks_real_tokens() {
        let seqs = vec![vec![7], vec![1, 2, 3], vec![4, 5]];
        let (ids, mask, batch, seq) = pad_batch(&seqs);
        assert_eq!((batch, seq), (3, 3));
        assert_eq!(ids, vec![7, 0, 0, 1, 2, 3, 4, 5, 0]);
        assert_eq!(mask, vec![1, 0, 0, 1, 1, 1, 1, 1, 0]);
    }

    #[test]
    fn pooling_picks_last_real_token_and_normalizes() {
        let device = Default::default();
        // Channel 0 is (position + 1) * 10, all other channels 1.0, so the
        // pooled channel 0 identifies which column was picked.
        let (batch, seq) = (2, 3);
        let mut data = vec![1.0f32; batch * seq * DIM];
        for pos in 0..seq {
            for row in 0..batch {
                data[(row * seq + pos) * DIM] = (pos + 1) as f32 * 10.0;
            }
        }
        let hidden = Tensor::<B, 3>::from_data(TensorData::new(data, [batch, seq, DIM]), &device);
        // Row 0 is one pad short: its last real token is column 1, not 2.
        let mask = vec![1, 1, 0, 1, 1, 1];
        let out = pool_and_normalize(hidden, &mask);
        assert_eq!(out.len(), 2);
        for v in &out {
            let norm: f32 = v.iter().map(|x| x * x).sum::<f32>().sqrt();
            assert!((norm - 1.0).abs() < 1e-4, "norm {norm}");
        }
        let expected0 = 20.0 / (20.0f32 * 20.0 + (DIM - 1) as f32).sqrt();
        let expected1 = 30.0 / (30.0f32 * 30.0 + (DIM - 1) as f32).sqrt();
        assert!((out[0][0] - expected0).abs() < 1e-4, "{}", out[0][0]);
        assert!((out[1][0] - expected1).abs() < 1e-4, "{}", out[1][0]);
    }

    /// Loads the real 2.2GB model and fetches the tokenizer (seconds, plus a
    /// network hit on first run), so it only runs on demand:
    /// `cargo test --features search -- --ignored`.
    #[test]
    #[ignore = "multi-GB model load; run explicitly"]
    fn embedder_produces_unit_vectors() {
        let embedder = Embedder::load().unwrap();
        let query = embedder.embed_query("what is attention?").unwrap();
        assert_eq!(query.len(), DIM);
        let norm: f32 = query.iter().map(|x| x * x).sum::<f32>().sqrt();
        assert!((norm - 1.0).abs() < 1e-4, "query norm {norm}");

        let docs = embedder
            .embed_documents(&["Attention lets a model weigh information.".to_string()])
            .unwrap();
        assert_eq!(docs.len(), 1);
        assert_eq!(docs[0].len(), DIM);
    }
}

/// Name the device variant the dispatch backend chose. Written as a match so a
/// newly enabled backend fails to compile here rather than silently reporting
/// the wrong thing.
fn device_name(device: &DispatchDevice) -> &'static str {
    match device {
        DispatchDevice::Metal(_) => "metal (gpu)",
        DispatchDevice::NdArray(_) => "cpu (ndarray)",
    }
}
