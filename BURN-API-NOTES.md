# burn + Qwen3-Embedding notes (spike-verified)

Scratch reference for implementing `src/search/embed.rs`. Everything below was
verified by actually compiling and running it — a spike loaded the weights and
produced real embeddings. Trust these over guesswork, and do **not** try to read
the burn crate source: it lives outside the project sandbox and is unreadable.

## How the model gets here

`build.rs` (only with `--features search`) downloads the ONNX from
`DarthVeigar/qwen3-embedding-0.6b-burn-onnx` and runs `burn-import`, which emits
**native Burn Rust** plus a weights file into `OUT_DIR`:

- `$OUT_DIR/model/qwen3-embedding-0.rs` — ~321KB of generated Burn code
- `$OUT_DIR/model/qwen3-embedding-0.bpk` — ~2.2GB weights in burn's own format

ONNX is therefore a *build-time* artifact only. Nothing at runtime needs ONNX
Runtime, Python, or the network.

`WIKI_SKIP_MODELGEN=1` skips the download+codegen for fast type-checking. Code
that references the generated module will not compile with it set; that is the
intended signal, not a bug to work around.

**External-data trap (already solved in build.rs, do not undo).** The graph is
4MB and names its 2.2GB of weights as *external data*, resolved relative to the
graph file's own directory. hf-hub stores downloads as symlinks into a
content-addressed blob store, so following the symlink lands in a directory
where the sibling is a hash, not `qwen3-embedding-0.6b.onnx.data`. burn-import
then panics with:

```
invalid tensor 'model.layers.0.self_attn.q_norm.weight' … uses external data
but no base_path provided
```

build.rs works around this by hardlinking both files under their real names into
`$OUT_DIR/onnx/` and pointing ModelGen there. Any change to how the model is
fetched has to preserve that "both files, real names, same directory" property.

## Including the generated model

```rust
// The generated code is no_std-friendly and refers to `alloc::vec::Vec`, which
// is NOT in scope in a normal std crate. Without this the build fails with
// "use of unresolved module or unlinked crate `alloc`".
extern crate alloc;

mod model {
    include!(concat!(env!("OUT_DIR"), "/model/qwen3-embedding-0.rs"));
}
```

The generated code uses `burn_store::{BurnpackStore, ModuleSnapshot}`, so
`burn-store` must be a dependency alongside `burn` (it already is, behind the
feature). Omitting it fails with `no method named 'load_from'`.

## The generated API

```rust
impl<B: Backend> Model<B> {
    pub fn new(device: &B::Device) -> Self;
    pub fn from_file<P: AsRef<Path>>(file: P, device: &B::Device) -> Self;  // loads the .bpk
    pub fn forward(
        &self,
        input_ids: Tensor<B, 2, Int>,       // [batch, seq]
        attention_mask: Tensor<B, 2, Int>,  // [batch, seq], 1 = real token
    ) -> Tensor<B, 3>;                      // [batch, seq, 1024] last hidden state
}
```

Load it with the `.bpk` beside the generated `.rs`:

```rust
let bpk = concat!(env!("OUT_DIR"), "/model/qwen3-embedding-0.bpk");
let model: model::Model<B> = model::Model::from_file(bpk, &device);
```

Verified output for one 8-token sequence: shape `[1, 8, 1024]`, all values
finite. Loading takes a few seconds and dominates a single call — which is the
whole reason for the `serve` daemon.

**Stack size.** `Model` is one struct holding 28 submodules, and building it
overflows the 2MB stack Rust gives a test thread:

```
thread '…' has overflowed its stack
fatal runtime error: stack overflow
```

The main thread's 8MB is enough in release, but debug frames are larger. Run
anything that loads the model with `RUST_MIN_STACK=67108864` (64MB), and give
any thread spawned to hold the model an explicit stack size —
`std::thread::Builder::new().stack_size(64 * 1024 * 1024)` — rather than relying
on the default.

## Turning hidden states into an embedding

Qwen3-Embedding specifies **last-token pooling**, not mean pooling: take the
hidden state at the final *real* token (the last position where
`attention_mask == 1`, which matters once batches are padded), then L2-normalise.

```rust
let hidden = model.forward(input_ids, attention_mask);   // [b, s, 1024]
// for row i, last real index = attention_mask[i].sum() - 1
let pooled = hidden.slice([i..i + 1, last..last + 1, 0..dim]).reshape([dim]);
let norm = pooled.clone().powf_scalar(2.0).sum().sqrt();
let unit = pooled / norm;                                 // cosine == dot product
```

The spike's unnormalised vector had L2 norm ≈ 86.7, so normalising is not
optional — LanceDB comparisons assume unit vectors.

## Query vs document asymmetry

Documents are embedded raw. **Queries take an instruction prefix**, per the model
card:

```
Instruct: {task_description}\nQuery: {query}
```

with a task description such as
`Given a search query, retrieve relevant passages that answer the query`.
Embedding a query without the prefix measurably degrades retrieval, and mixing
the two conventions in one index is worse than using neither.

## Tokenizer

`tokenizers` crate, loading Qwen's `tokenizer.json`. It is *not* in the ONNX
repo; fetch it from `Qwen/Qwen3-Embedding-0.6B` (same hf-hub pattern build.rs
uses) or vendor it. Vocab is 151669 and the embedding matrix is `[151669, 1024]`,
so a tokenizer from a different Qwen model will silently produce out-of-range
ids.

Pad to the longest sequence in the batch and build `attention_mask` accordingly;
the model has no pad-token handling of its own.

## Backend

`burn::backend::NdArray<f32>` is the portable CPU backend and is what the spike
used. `burn-wgpu` (Metal/Vulkan) and `burn-cuda` are the accelerated options and
are **not** currently dependencies — adding one is a deliberate step, not a
drive-by.

Dimensions: hidden 1024, 28 layers, 16 heads, 8 KV heads.

## Corrections from the embed.rs implementation (verified by compiling)

- `burn::backend::NdArray` is gated behind burn's **`ndarray` feature**:
  `burn = { version = "0.21", features = ["ndarray"], optional = true }`.
  Without it the import fails with "no `NdArray` in `backend`".
- The device associated type is on **`BackendTypes`**, not `Backend`, in burn
  0.21: write `<B as BackendTypes>::Device` (import from
  `burn::tensor::backend::BackendTypes`). `<B as Backend>::Device` fails with
  "cannot find associated type `Device` in trait `Backend`"; the generated
  code's `B::Device` only resolves because `burn::prelude::*` pulls the
  supertrait into scope.
- `tokenizers` 0.23's `Error` is a boxed trait object
  (`Box<dyn Error + Send + Sync>`), so an `Error::source()` arm returning it
  needs `Some(&**source)`, not `Some(source)`.
- `extern crate alloc;` must sit **inside** `mod model { ... }` (or at the
  crate root): a sibling-module declaration is not in scope for the included
  code's `alloc::vec::Vec` paths.
