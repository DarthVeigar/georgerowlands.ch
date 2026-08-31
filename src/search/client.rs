//! Talking to the `serve` daemon from a one-shot CLI invocation.
//!
//! Deliberately dumb: connect, write one line, read one line, close. All the
//! expensive state (the model, the open index) lives in the daemon, which is
//! the whole point — loading the weights per command would cost ~28s.
//!
//! A missing daemon is reported, never started: silently spawning a background
//! process that loads gigabytes is a surprising thing for a search command to do.

use std::io::{BufRead, BufReader, IsTerminal, Write};
use std::time::Instant;
use std::os::unix::net::UnixStream;
use std::path::{Path, PathBuf};

use crate::error::WikiError;

use super::protocol::{Request, Response, SOCKET_NAME};
use super::store::INDEX_DIR;

/// Path of the daemon socket for a given vault.
pub fn socket_path(vault_root: impl AsRef<Path>) -> PathBuf {
    vault_root.as_ref().join(INDEX_DIR).join(SOCKET_NAME)
}

/// Send one request and wait for its response.
pub fn send(vault_root: impl AsRef<Path>, request: &Request) -> Result<Response, WikiError> {
    let path = socket_path(&vault_root);
    let stream = UnixStream::connect(&path).map_err(|e| {
        WikiError::Search(format!(
            "no search daemon at {} ({e}); start one with `wiki serve`",
            path.display()
        ))
    })?;

    let mut writer = stream
        .try_clone()
        .map_err(|e| WikiError::Search(format!("cannot split socket: {e}")))?;
    let mut line = serde_json::to_string(request)?;
    line.push('\n');
    writer
        .write_all(line.as_bytes())
        .map_err(|e| WikiError::Search(format!("cannot send request: {e}")))?;
    writer
        .flush()
        .map_err(|e| WikiError::Search(format!("cannot flush request: {e}")))?;

    // The daemon may send Progress lines before the real answer, so read until
    // something that is not progress arrives.
    let mut reader = BufReader::new(stream);
    let mut bar = ProgressBar::new();
    let response = loop {
        let mut reply = String::new();
        reader
            .read_line(&mut reply)
            .map_err(|e| WikiError::Search(format!("cannot read response: {e}")))?;
        if reply.trim().is_empty() {
            // The daemon closed without answering — usually it died mid-request.
            return Err(WikiError::Search(
                "search daemon closed the connection without responding".into(),
            ));
        }
        match serde_json::from_str::<Response>(reply.trim())? {
            Response::Progress { done, total, phase } => bar.update(done, total, &phase),
            other => break other,
        }
    };
    bar.finish();
    // Surface a daemon-side failure as an error here, so callers only ever see
    // the shapes they asked for.
    if let Response::Error { message } = response {
        // Already formatted daemon-side; re-wrapping would prefix it twice.
        return Err(WikiError::Daemon(message));
    }
    Ok(response)
}


/// A one-line progress bar on **stderr**, so `--format json` on stdout stays
/// machine-readable while a long index still shows signs of life.
///
/// Redirected output gets periodic plain lines instead of carriage returns,
/// which would otherwise fill a log file with control characters.
struct ProgressBar {
    started: Instant,
    tty: bool,
    last_line: usize,
    drawn: bool,
}

impl ProgressBar {
    fn new() -> ProgressBar {
        ProgressBar {
            started: Instant::now(),
            tty: std::io::stderr().is_terminal(),
            last_line: 0,
            drawn: false,
        }
    }

    fn update(&mut self, done: usize, total: usize, phase: &str) {
        let elapsed = self.started.elapsed().as_secs_f64();
        if total == 0 {
            // Work whose size is not known yet (scanning the vault).
            if self.tty {
                eprint!("\r  {phase}…");
                let _ = std::io::stderr().flush();
                self.drawn = true;
            }
            return;
        }

        let frac = done as f64 / total as f64;
        // ETA from observed rate; meaningless until something has finished.
        let eta = if done > 0 {
            let remaining = (total - done) as f64 * (elapsed / done as f64);
            format!(" eta {}", human_secs(remaining))
        } else {
            String::new()
        };

        if self.tty {
            const WIDTH: usize = 28;
            let filled = (frac * WIDTH as f64).round() as usize;
            let bar: String = "█".repeat(filled) + &"░".repeat(WIDTH - filled);
            eprint!(
                "\r  {bar} {:>3.0}%  {done}/{total} {phase}{eta}   ",
                frac * 100.0
            );
            let _ = std::io::stderr().flush();
            self.drawn = true;
        } else if done == total || done >= self.last_line + PLAIN_STEP {
            // Not a terminal: occasional lines, no carriage returns.
            self.last_line = done;
            eprintln!("  {done}/{total} {phase} ({:.0}%){eta}", frac * 100.0);
        }
    }

    fn finish(&mut self) {
        if self.drawn {
            eprintln!();
        }
    }
}

/// How many items between plain-text progress lines when stderr is not a tty.
const PLAIN_STEP: usize = 200;

fn human_secs(secs: f64) -> String {
    if secs < 90.0 {
        format!("{secs:.0}s")
    } else {
        format!("{:.0}m{:02.0}s", secs / 60.0, secs % 60.0)
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn missing_daemon_says_how_to_start_one() {
        let dir = std::env::temp_dir().join(format!("wiki-client-{}", std::process::id()));
        let err = send(&dir, &Request::Ping).unwrap_err();
        let msg = err.to_string();
        assert!(msg.contains("wiki serve"), "unhelpful error: {msg}");
    }

    #[test]
    fn socket_lives_under_the_index_dir() {
        let path = socket_path("/tmp/vault");
        assert!(path.ends_with(format!("{INDEX_DIR}/{SOCKET_NAME}")), "{path:?}");
    }
}
