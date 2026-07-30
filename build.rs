//! Converts the Qwen3-Embedding ONNX model into native Burn code, for the
//! `search` feature only.
//!
//! Cargo runs one build script for the whole crate, so this must stay inert for
//! `lint` and `fetch`: without `--features search` it returns immediately and
//! costs nothing. With the feature on it downloads the model once (cached by
//! hf-hub under ~/.cache/huggingface) and runs burn-import, which is itself
//! cached — the ~2.4GB fetch and the codegen only happen on a cold build.
//!
//! The model is a self-made export: the prebuilt onnx-community one is
//! ORT-optimized and emits fused ops (RotaryEmbedding, MultiHeadAttention,
//! SimplifiedLayerNormalization) that burn-onnx does not implement. See the
//! model card at the repo below for the export recipe.

fn main() {
    println!("cargo:rerun-if-changed=build.rs");

    #[cfg(feature = "search")]
    search::generate();
}

#[cfg(feature = "search")]
mod search {
    use burn_import::onnx::ModelGen;
    use hf_hub::HFClientSync;

    const OWNER: &str = "DarthVeigar";
    const MODEL: &str = "qwen3-embedding-0.6b-burn-onnx";
    const GRAPH: &str = "qwen3-embedding-0.6b.onnx";
    /// External weights, which must sit beside the graph for burn-import to find them.
    const WEIGHTS: &str = "qwen3-embedding-0.6b.onnx.data";

    pub fn generate() {
        println!("cargo:rerun-if-env-changed=WIKI_SKIP_MODELGEN");
        // Escape hatch for working on the search code without the model: the
        // download and codegen take minutes and ~5GB, which is wasted effort
        // when you are only type-checking. Anything that calls the model will
        // fail to compile, which is the intended signal.
        if std::env::var_os("WIKI_SKIP_MODELGEN").is_some() {
            println!("cargo:warning=WIKI_SKIP_MODELGEN set; skipping Qwen3 ONNX codegen");
            return;
        }

        let client = HFClientSync::new().expect("hf-hub client");
        let repo = client.model(OWNER, MODEL);
        // Fetch the weights first: the graph names them as external data and
        // burn-import expects to find them in the same directory.
        let _weights = repo
            .download_file()
            .filename(WEIGHTS)
            .send()
            .expect("download onnx weights");
        let graph = repo
            .download_file()
            .filename(GRAPH)
            .send()
            .expect("download onnx graph");

        println!("cargo:rerun-if-changed={}", graph.display());

        ModelGen::new()
            .input(graph.to_str().expect("utf-8 model path"))
            .out_dir("model/")
            .run_from_script();
    }
}
