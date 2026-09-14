//! What the machine can offer the embedding model.
//!
//! The device is chosen at runtime by burn's dispatch backend, not here and not
//! at compile time: `DispatchDevice::default()` prefers CUDA, then Metal, and
//! falls back to a CPU backend, so one binary adapts to the machine it runs on.
//! [`embed::Embedder::device_name`] reports what it actually got.
//!
//! What this module adds is the memory picture, so `serve` can warn before a
//! machine too small for the weights starts a slow load that ends in the OOM
//! killer.

use std::process::Command;

use burn::DispatchDevice;

/// Resident size of Qwen3-Embedding-0.6B in f32, plus room for activations.
/// Below roughly this much RAM the load will thrash or be killed.
const MODEL_FOOTPRINT_GB: f64 = 3.0;

/// Assumed when the OS will not tell us; low enough to warn rather than to
/// promise a machine is fine.
const ASSUMED_MEMORY_GB: f64 = 8.0;

/// Which device to run the model on. `Auto` follows burn's own preference
/// order (CUDA, then Metal, then CPU); the rest force a choice, which is what
/// you want to compare backends or to work around a GPU that misbehaves.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub enum Device {
    Auto,
    Cpu,
    Metal,
}

impl Device {
    /// Resolve to a concrete dispatch device.
    pub fn resolve(self) -> DispatchDevice {
        match self {
            Device::Auto => DispatchDevice::default(),
            Device::Cpu => DispatchDevice::NdArray(Default::default()),
            Device::Metal => DispatchDevice::Metal(Default::default()),
        }
    }
}

/// The compute environment `serve` will run in.
#[derive(Debug, Clone, PartialEq)]
pub struct Hardware {
    /// Backend actually compiled in — "cpu" until a GPU backend is a dependency.
    pub backend: &'static str,
    pub total_memory_gb: f64,
}

impl Hardware {
    /// Whether the model plausibly fits. A warning, not a refusal: the number
    /// is total RAM, not what is free, so it can only ever be advisory.
    pub fn fits_model(&self) -> bool {
        self.total_memory_gb >= MODEL_FOOTPRINT_GB
    }
}

/// Describe the current machine.
pub fn detect() -> Hardware {
    Hardware {
        backend: "cpu",
        total_memory_gb: total_memory_gb().unwrap_or(ASSUMED_MEMORY_GB),
    }
}

/// Total physical memory, or `None` if the platform will not say.
fn total_memory_gb() -> Option<f64> {
    let bytes = if cfg!(target_os = "macos") {
        // `sysctl -n hw.memsize` is bytes on a single line.
        run("sysctl", &["-n", "hw.memsize"])?.trim().parse::<f64>().ok()?
    } else {
        // /proc/meminfo reports "MemTotal:  N kB".
        let meminfo = std::fs::read_to_string("/proc/meminfo").ok()?;
        let kb = meminfo
            .lines()
            .find_map(|l| l.strip_prefix("MemTotal:"))?
            .split_whitespace()
            .next()?
            .parse::<f64>()
            .ok()?;
        kb * 1024.0
    };
    Some(bytes / 1024.0 / 1024.0 / 1024.0)
}

fn run(program: &str, args: &[&str]) -> Option<String> {
    let out = Command::new(program).args(args).output().ok()?;
    out.status
        .success()
        .then(|| String::from_utf8_lossy(&out.stdout).into_owned())
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn detect_reports_a_plausible_machine() {
        let hw = detect();
        assert_eq!(hw.backend, "cpu");
        // Any real machine has more than a token amount and less than a datacentre.
        assert!(hw.total_memory_gb > 0.5, "memory {}", hw.total_memory_gb);
        assert!(hw.total_memory_gb < 10_000.0, "memory {}", hw.total_memory_gb);
    }

    #[test]
    fn fits_model_tracks_the_footprint() {
        let small = Hardware { backend: "cpu", total_memory_gb: 1.0 };
        let big = Hardware { backend: "cpu", total_memory_gb: 32.0 };
        assert!(!small.fits_model());
        assert!(big.fits_model());
    }
}
