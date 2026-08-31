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
    use std::fs;
    use std::path::{Path, PathBuf};

    const OWNER: &str = "DarthVeigar";
    const MODEL: &str = "qwen3-embedding-0.6b-burn-onnx";
    /// The float-mask export. The earlier int-mask one is still in the repo but
    /// is CPU-only: it carries HF's boolean causal-mask logic, which burn 0.21
    /// runs on `ndarray` alone. Keep the name dot-free — burn-import derives the
    /// generated module name from the filename and truncates at the first dot.
    const GRAPH: &str = "qwen3-fp32mask.onnx";
    /// External weights, which must sit beside the graph for burn-import to find them.
    const WEIGHTS: &str = "qwen3-fp32mask.onnx.data";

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

        // Local override, for iterating on a re-exported model before it is
        // published. Points at the .onnx; its .onnx.data must sit beside it.
        if let Some(local) = std::env::var_os("WIKI_ONNX_PATH") {
            let graph = PathBuf::from(local);
            println!("cargo:rerun-if-changed={}", graph.display());
            println!("cargo:warning=using local ONNX at {}", graph.display());
            ModelGen::new()
                .input(graph.to_str().expect("utf-8 model path"))
                .out_dir("model/")
                .run_from_script();
            return;
        }
        println!("cargo:rerun-if-env-changed=WIKI_ONNX_PATH");

        let client = HFClientSync::new().expect("hf-hub client");
        let repo = client.model(OWNER, MODEL);
        // Fetch the weights first: the graph names them as external data and
        // burn-import expects to find them in the same directory.
        let weights = repo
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

        // hf-hub stores files as symlinks into a content-addressed blob store.
        // The graph names its 2.2GB weights as external data resolved relative
        // to the graph's own directory, and once the symlink is followed that
        // directory is the blob store, where the sibling is a hash rather than
        // `*.onnx.data`. Materialise both under their real names in one
        // directory; hardlinks keep it free, with a copy as the fallback for a
        // cross-device cache.
        let staged = PathBuf::from(std::env::var("OUT_DIR").expect("OUT_DIR")).join("onnx");
        fs::create_dir_all(&staged).expect("create onnx staging dir");
        let graph = link_or_copy(&graph, &staged.join(GRAPH));
        link_or_copy(&weights, &staged.join(WEIGHTS));

        ModelGen::new()
            .input(graph.to_str().expect("utf-8 model path"))
            .out_dir("model/")
            .run_from_script();
    }

    /// Hardlink `src` to `dst` (free, same filesystem), falling back to a copy.
    /// Returns `dst`. An existing `dst` is reused so rebuilds stay cheap.
    fn link_or_copy(src: &Path, dst: &Path) -> PathBuf {
        if dst.exists() {
            return dst.to_path_buf();
        }
        let src = fs::canonicalize(src).expect("resolve model path");
        if fs::hard_link(&src, dst).is_err() {
            fs::copy(&src, dst).expect("stage model file");
        }
        dst.to_path_buf()
    }
}
