//! `wiki` — the CLI shim over the library core. Thin on purpose: parse args,
//! load the vault, dispatch, print (human or JSON). All logic lives in `wiki::*`.

use std::path::PathBuf;
use std::process::ExitCode;

use clap::{Parser, Subcommand, ValueEnum};

use wiki::error::WikiError;
use wiki::{fetch, lint, Vault};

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
