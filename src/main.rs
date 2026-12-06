//! `wiki`: the CLI shim over the library core. Thin on purpose: parse args,
//! load the vault, dispatch, print (human or JSON). All logic lives in `wiki::*`.

use std::path::PathBuf;
use std::process::ExitCode;

use clap::{Parser, Subcommand, ValueEnum};

use wiki::error::WikiError;
use wiki::{fetch, lint, sources, Vault};

#[derive(Parser)]
#[command(name = "wiki", version, about = "Deterministic helper for the LLM-wiki vault")]
struct Cli {
    /// Vault path (default: $WIKI_PATH, else ./vault).
    #[arg(long, global = true)]
    vault: Option<PathBuf>,

    /// Output format.
    #[arg(long, global = true, value_enum, default_value_t = Format::Human)]
    format: Format,

    #[command(subcommand)]
    command: Command,
}

#[derive(Subcommand)]
enum SourceAction {
    /// Register a file or directory under raw/ and print the id pages should cite.
    Add {
        /// The source, as raw/..., a path under raw/, or a path from the working directory.
        path: PathBuf,
        /// What it is.
        #[arg(long, value_enum)]
        kind: SourceKind,
        /// The work's title. For a private source, only a general label such as its course.
        #[arg(long)]
        title: String,
        /// The part of the work, when the file is one of several (e.g. "Chapter 2: Tightness").
        #[arg(long)]
        part: Option<String>,
        /// A public link (arXiv, the book's page, the video).
        #[arg(long, conflicts_with = "private")]
        url: Option<String>,
        /// The file must not be shared: the site shows the title alone.
        #[arg(long)]
        private: bool,
        /// Do not show it on the site at all (my own earlier notes). Implies --private.
        #[arg(long)]
        hidden: bool,
    },
}

#[derive(Clone, Copy, ValueEnum)]
enum SourceKind {
    Paper,
    Book,
    Article,
    Video,
    Lecture,
    Notes,
}

#[derive(Clone, Copy, ValueEnum)]
enum Format {
    Human,
    Json,
}

#[derive(Subcommand)]
enum Command {
    /// Mechanical checks: broken links, orphans, frontmatter, assets, tags, sources.
    Lint,
    /// Download + unpack an arXiv paper (PDF + LaTeX source + figures) into raw/papers/.
    Fetch {
        /// arXiv id or URL (e.g. 1706.03762 or https://arxiv.org/abs/1706.03762).
        arxiv: String,
        /// Filename slug for the saved files (default: the arXiv id).
        #[arg(long)]
        slug: Option<String>,
        /// Do not copy embeddable figures into assets/<slug>/.
        #[arg(long)]
        no_figures: bool,
    },
    /// Manage the source registry (pages cite raw sources as `src:<id>`).
    Source {
        #[command(subcommand)]
        action: SourceAction,
    },
    /// Run the search daemon in the foreground: loads the embedding model once
    /// and answers `index`/`search` over a socket in the vault's index dir.
    #[cfg(feature = "search")]
    Serve {
        /// Device for the embedding model. `auto` follows burn's preference
        /// (CUDA, then Metal, then CPU); force one to compare backends, or to
        /// fall back when a GPU backend has a gap.
        #[arg(long, value_enum, default_value_t = BackendChoice::Auto)]
        backend: BackendChoice,
    },
    /// (Re)index the vault through a running daemon.
    #[cfg(feature = "search")]
    Index {
        /// Re-embed every chunk instead of only those whose text changed.
        #[arg(long)]
        rebuild: bool,
    },
    /// Search the vault through a running daemon.
    #[cfg(feature = "search")]
    Search {
        /// What to look for.
        query: String,
        /// hybrid fuses keyword and meaning; lexical is BM25 only (no model);
        /// semantic is nearest-neighbour only; regex matches the pattern
        /// literally, like grep, with no ranking model at all.
        #[arg(long, value_enum, default_value_t = SearchMode::Hybrid)]
        mode: SearchMode,
        #[arg(long, default_value_t = 10)]
        limit: usize,
        /// SQL-ish predicate over metadata, e.g. "kind = 'paper' AND year >= 2017".
        #[arg(long)]
        filter: Option<String>,
        /// Hybrid fusion constant. Lower lets a single strong hit dominate;
        /// higher weighs the keyword and meaning rankings more evenly.
        #[arg(long, default_value_t = 60.0)]
        rrf_k: f32,
        /// How deep each side of a hybrid search looks, as a multiple of
        /// --limit. Higher finds passages strong on one side only, and costs
        /// a little more work per query.
        #[arg(long, default_value_t = 4)]
        candidates: usize,
    },
    /// Ask a running daemon to exit.
    #[cfg(feature = "search")]
    Stop,
}

#[cfg(feature = "search")]
#[derive(Clone, Copy, ValueEnum)]
enum BackendChoice {
    Auto,
    Cpu,
    Metal,
}

#[cfg(feature = "search")]
impl From<BackendChoice> for wiki::search::backend::Device {
    fn from(c: BackendChoice) -> Self {
        use wiki::search::backend::Device;
        match c {
            BackendChoice::Auto => Device::Auto,
            BackendChoice::Cpu => Device::Cpu,
            BackendChoice::Metal => Device::Metal,
        }
    }
}

#[cfg(feature = "search")]
#[derive(Clone, Copy, ValueEnum)]
enum SearchMode {
    Hybrid,
    Lexical,
    Semantic,
    Regex,
}

#[cfg(feature = "search")]
impl From<SearchMode> for wiki::search::protocol::WireMode {
    fn from(m: SearchMode) -> Self {
        use wiki::search::protocol::WireMode;
        match m {
            SearchMode::Hybrid => WireMode::Hybrid,
            SearchMode::Lexical => WireMode::Lexical,
            SearchMode::Semantic => WireMode::Semantic,
            SearchMode::Regex => WireMode::Regex,
        }
    }
}

fn main() -> ExitCode {
    let cli = Cli::parse();
    match run(&cli) {
        Ok(code) => code,
        Err(e) => {
            eprintln!("error: {e}");
            ExitCode::FAILURE
        }
    }
}

fn run(cli: &Cli) -> Result<ExitCode, WikiError> {
    let root = resolve_vault(cli.vault.clone());
    let vault = Vault::load(&root)?;

    match &cli.command {
        Command::Lint => {
            let report = lint::run(&vault);
            match cli.format {
                Format::Json => println!("{}", serde_json::to_string_pretty(&report)?),
                Format::Human => print_lint(&report),
            }
            Ok(if report.has_errors() { ExitCode::FAILURE } else { ExitCode::SUCCESS })
        }
        Command::Fetch { arxiv, slug, no_figures } => {
            let fetched = fetch::fetch(&vault.root, arxiv, slug.as_deref(), !no_figures)?;
            match cli.format {
                Format::Json => println!("{}", serde_json::to_string_pretty(&fetched)?),
                Format::Human => print_fetch(&fetched),
            }
            Ok(ExitCode::SUCCESS)
        }
        Command::Source { action: SourceAction::Add { path, kind, title, part, url, private, hidden } } => {
            let kind = kind.to_possible_value().expect("every kind has a name").get_name().to_string();
            let source = sources::Source {
                kind,
                title: title.clone(),
                part: part.clone(),
                url: url.clone(),
                private: *private || *hidden,
                hidden: *hidden,
            };
            let added = sources::add(&vault.root, path, source)?;
            match cli.format {
                Format::Json => println!("{}", serde_json::to_string_pretty(&added)?),
                Format::Human if added.existing => {
                    println!("already registered: raw/{} is src:{}", added.path, added.id)
                }
                Format::Human => println!("registered raw/{} as src:{}", added.path, added.id),
            }
            Ok(ExitCode::SUCCESS)
        }
        #[cfg(feature = "search")]
        Command::Serve { backend } => {
            wiki::search::serve::run(&vault.root, (*backend).into())?;
            Ok(ExitCode::SUCCESS)
        }
        #[cfg(feature = "search")]
        Command::Index { rebuild } => {
            use wiki::search::protocol::{Request, Response};
            let reply = wiki::search::client::send(&vault.root, &Request::Index { rebuild: *rebuild })?;
            match reply {
                Response::Indexed(report) => {
                    match cli.format {
                        Format::Json => println!("{}", serde_json::to_string_pretty(&report)?),
                        Format::Human => println!(
                            "{} pages, {} chunks: {} indexed, {} unchanged, {} removed",
                            report.pages,
                            report.chunks,
                            report.indexed,
                            report.skipped,
                            report.deleted
                        ),
                    }
                    Ok(ExitCode::SUCCESS)
                }
                other => Err(unexpected(other)),
            }
        }
        #[cfg(feature = "search")]
        Command::Search { query, mode, limit, filter, rrf_k, candidates } => {
            use wiki::search::protocol::{Request, Response, WireTuning};
            let request = Request::Search {
                query: query.clone(),
                mode: (*mode).into(),
                limit: *limit,
                filter: filter.clone(),
                tuning: WireTuning { rrf_k: *rrf_k, candidate_factor: *candidates },
            };
            match wiki::search::client::send(&vault.root, &request)? {
                Response::Results(hits) => {
                    match cli.format {
                        Format::Json => println!("{}", serde_json::to_string_pretty(&hits)?),
                        Format::Human => print_hits(&hits),
                    }
                    Ok(ExitCode::SUCCESS)
                }
                other => Err(unexpected(other)),
            }
        }
        #[cfg(feature = "search")]
        Command::Stop => {
            use wiki::search::protocol::Request;
            wiki::search::client::send(&vault.root, &Request::Shutdown)?;
            println!("daemon stopping");
            Ok(ExitCode::SUCCESS)
        }
    }
}

/// The daemon answered with a shape this command did not ask for.
#[cfg(feature = "search")]
fn unexpected(response: wiki::search::protocol::Response) -> WikiError {
    WikiError::Search(format!("unexpected response from daemon: {response:?}"))
}

#[cfg(feature = "search")]
fn print_hits(hits: &[wiki::search::protocol::WireHit]) {
    if hits.is_empty() {
        println!("no matches");
        return;
    }
    for hit in hits {
        let title = hit.title.as_deref().unwrap_or(&hit.slug);
        // Heading is empty for a page's lead section.
        if hit.heading.is_empty() {
            println!("{:>8.3}  {}  ({})", hit.score, title, hit.slug);
        } else {
            println!("{:>8.3}  {} › {}  ({})", hit.score, title, hit.heading, hit.slug);
        }
    }
}

/// --vault wins, then $WIKI_PATH, then ./vault.
fn resolve_vault(flag: Option<PathBuf>) -> PathBuf {
    flag.or_else(|| std::env::var_os("WIKI_PATH").map(PathBuf::from))
        .unwrap_or_else(|| PathBuf::from("vault"))
}

fn print_fetch(f: &fetch::Fetched) {
    println!("fetched arXiv:{}", f.id);
    println!("  pdf:     {}", f.pdf.display());
    match &f.source_dir {
        Some(dir) => println!(
            "  source:  {} ({} tex, {} embeddable fig, {} convertible fig, {} other)",
            dir.display(),
            f.tex_files.len(),
            f.figures_embeddable.len(),
            f.figures_convertible.len(),
            f.other_files.len(),
        ),
        None => println!("  source:  (none; PDF-only submission)"),
    }
    if !f.tex_files.is_empty() {
        println!("  tex:     {}", f.tex_files.join(", "));
    }
    if !f.figures_copied.is_empty() {
        println!("  copied {} figure(s) -> assets/{}/", f.figures_copied.len(), f.slug);
    }
    if !f.figures_convertible.is_empty() {
        println!(
            "  note:    {} figure(s) are pdf/eps and need conversion before embedding",
            f.figures_convertible.len()
        );
    }
    for w in &f.warnings {
        println!("  ! {w}");
    }
}

fn print_lint(report: &lint::Report) {
    for f in &report.findings {
        let loc = match f.line {
            Some(l) => format!("{}:{}", f.page, l),
            None => f.page.clone(),
        };
        let sev = match f.severity {
            lint::Severity::Error => "error",
            lint::Severity::Warning => "warn",
        };
        println!("{sev:>5}  {loc}  [{}] {}", f.rule, f.message);
    }
    if report.findings.is_empty() {
        println!("clean: {} pages, no issues", report.pages);
    } else {
        println!(
            "\n{} error(s), {} warning(s) across {} pages",
            report.error_count(),
            report.warning_count(),
            report.pages
        );
    }
}
