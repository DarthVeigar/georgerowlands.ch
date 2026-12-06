//! Integration tests over a fixture vault with deliberately planted problems.

use std::path::PathBuf;

use wiki::{lint, Vault};

fn fixture_vault() -> PathBuf {
    PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("tests/fixtures/vault")
}

#[test]
fn lint_flags_exactly_the_planted_problems() {
    let vault = Vault::load(fixture_vault()).expect("load fixture vault");
    let report = lint::run(&vault);

    let has = |page: &str, rule: &str| {
        report
            .findings
            .iter()
            .any(|f| f.page.ends_with(page) && f.rule == rule)
    };

    assert!(has("broken-link.md", "broken-link"), "broken wikilink not flagged");
    assert!(has("broken-link.md", "missing-asset"), "missing image not flagged");
    assert!(has("no-frontmatter.md", "frontmatter"), "missing frontmatter not flagged");
    assert!(has("orphan.md", "orphan"), "orphan page not flagged");
    assert!(has("bad-tag.md", "unknown-tag"), "out-of-taxonomy tag not flagged");
    assert!(has("also-good.md", "broken-source"), "unregistered source id not flagged");
    assert!(has("orphan.md", "source-path"), "raw path in sources not flagged");
    assert!(has("bad-tag.md", "raw-name"), "raw path in a note body not flagged");

    // The clean page produces no findings.
    assert!(!report.findings.iter().any(|f| f.page == "concepts/good.md"));
    assert!(report.has_errors(), "report should have at least one error");
}
