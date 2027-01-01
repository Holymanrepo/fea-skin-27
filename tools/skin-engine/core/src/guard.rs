//! Payload manifest SHA-256 verification and `stadium-city.uss` guard enforcement.

use std::collections::HashMap;
use std::fs;
use std::path::{Path, PathBuf};

use serde::{Deserialize, Serialize};

use crate::error::{Error, IoContext, Result};
use crate::util;

pub const GUARD_REL_PAYLOAD: &str = "skin/fea-27/modules/stadium-city.uss";
pub const GUARD_REL_SKIN: &str = "modules/stadium-city.uss";
pub const GUARD_EXPECTED_SHA256: &str =
    "65962528c19937bfe28886e691e85c68dd180de603dcce71dbba79f31c4529e6";
pub const CONTACT: &str = "X: @femrealbayrak";

#[derive(Clone, Debug, Deserialize, Serialize)]
pub struct ManifestGuard {
    pub path: String,
    pub sha256: String,
}

#[derive(Clone, Debug, Deserialize, Serialize)]
pub struct ManifestFile {
    pub path: String,
    pub size: u64,
    pub sha256: String,
}

#[derive(Clone, Debug, Deserialize, Serialize)]
pub struct PayloadManifest {
    pub schema: u32,
    pub version: String,
    #[serde(default)]
    pub contact: String,
    #[serde(default)]
    pub platform: Option<String>,
    pub guard: ManifestGuard,
    pub files: Vec<ManifestFile>,
}

pub fn verify_guard_file(path: &Path) -> bool {
    if !path.is_file() {
        return false;
    }
    util::sha256_file(path, |_| {})
        .map(|actual| actual.eq_ignore_ascii_case(GUARD_EXPECTED_SHA256))
        .unwrap_or(false)
}

pub fn load_manifest(payload_dir: &Path) -> Result<PayloadManifest> {
    let path = payload_dir.join("manifest.json");
    let text = fs::read_to_string(&path).ctx(|| format!("Could not read {}", path.display()))?;
    serde_json::from_str(&text)
        .map_err(|e| Error::Manifest(format!("Invalid payload manifest.json: {e}")))
}

/// Verifies `manifest.json`, the `stadium-city.uss` guard, and every file's size + SHA-256.
pub fn verify_payload_full(payload_dir: &Path) -> Result<PayloadManifest> {
    let manifest = load_manifest(payload_dir)?;
    if manifest.guard.path != GUARD_REL_PAYLOAD
        || !manifest
            .guard
            .sha256
            .eq_ignore_ascii_case(GUARD_EXPECTED_SHA256)
    {
        return Err(Error::Manifest(
            "Payload manifest guard does not match expected stadium-city.uss SHA-256.".into(),
        ));
    }

    let guard_entry = manifest
        .files
        .iter()
        .find(|f| f.path == GUARD_REL_PAYLOAD)
        .ok_or_else(|| {
            Error::Manifest("Payload manifest is missing the stadium-city.uss entry.".into())
        })?;
    if !guard_entry
        .sha256
        .eq_ignore_ascii_case(GUARD_EXPECTED_SHA256)
    {
        return Err(Error::Manifest(
            "Manifest stadium-city.uss entry hash mismatches guard.".into(),
        ));
    }

    let guard_file = to_local(payload_dir, GUARD_REL_PAYLOAD);
    if !verify_guard_file(&guard_file) {
        return Err(Error::HashMismatch {
            name: GUARD_REL_PAYLOAD.to_string(),
            expected: GUARD_EXPECTED_SHA256.to_string(),
            actual: util::sha256_file(&guard_file, |_| {}).unwrap_or_else(|_| "missing".into()),
        });
    }

    verify_subtree(payload_dir, &manifest, "", None)?;
    Ok(manifest)
}

/// Verifies every manifest entry under `prefix` inside `subtree_root`.
pub fn verify_subtree(
    subtree_root: &Path,
    manifest: &PayloadManifest,
    prefix: &str,
    hash_overrides: Option<&HashMap<String, String>>,
) -> Result<()> {
    let prefix_slash = if prefix.is_empty() {
        String::new()
    } else {
        format!("{}/", prefix.trim_end_matches('/'))
    };

    for entry in &manifest.files {
        let rel = if prefix_slash.is_empty() {
            entry.path.as_str()
        } else if let Some(rest) = entry.path.strip_prefix(&prefix_slash) {
            rest
        } else {
            continue;
        };

        let local = to_local(subtree_root, rel);
        if !local.is_file() {
            return Err(Error::Manifest(format!("Missing payload file: {}", entry.path)));
        }
        let expected = hash_overrides
            .and_then(|map| map.get(&entry.path))
            .map(String::as_str)
            .unwrap_or(entry.sha256.as_str());

        let actual = util::sha256_file(&local, |_| {})?;
        if !actual.eq_ignore_ascii_case(expected) {
            return Err(Error::HashMismatch {
                name: entry.path.clone(),
                expected: expected.to_string(),
                actual,
            });
        }
    }
    Ok(())
}

/// Locates the bundled or adjacent `payload/` directory.
pub fn resolve_payload_dir(explicit: Option<&Path>) -> Option<PathBuf> {
    let mut candidates = Vec::new();
    if let Some(p) = explicit {
        candidates.push(p.to_path_buf());
    }
    if let Some(env_p) = std::env::var_os("FEA27_PAYLOAD_DIR").filter(|v| !v.is_empty()) {
        candidates.push(PathBuf::from(env_p));
    }
    if let Ok(exe) = std::env::current_exe() {
        if let Some(dir) = exe.parent() {
            candidates.push(dir.join("payload"));
            candidates.push(dir.join("resources").join("payload"));
            // macOS .app/Contents/MacOS/fea-companion -> ../Resources/payload
            candidates.push(dir.join("../Resources/payload"));
            // Linux /usr/bin/fea-companion -> ../lib/fea-companion/payload
            candidates.push(dir.join("../lib/fea-companion/payload"));
            // Dev mode: target/{debug,release}/fea-cli -> ../../dist/fea-companion-payload-*
            for ancestor in dir.ancestors().take(5) {
                let dist = ancestor.join("dist");
                if dist.is_dir() {
                    if let Ok(entries) = fs::read_dir(&dist) {
                        let mut found: Vec<PathBuf> = entries
                            .flatten()
                            .map(|e| e.path())
                            .filter(|p| {
                                p.is_dir()
                                    && p.file_name()
                                        .and_then(|n| n.to_str())
                                        .is_some_and(|n| n.starts_with("fea-companion-payload-"))
                            })
                            .collect();
                        found.sort();
                        if let Some(latest) = found.pop() {
                            candidates.push(latest);
                        }
                    }
                }
            }
        }
    }
    if let Ok(cwd) = std::env::current_dir() {
        candidates.push(cwd.join("payload"));
        for ancestor in cwd.ancestors().take(4) {
            let candidate = ancestor.join("dist").join("fea-companion-payload-0.3.0");
            candidates.push(candidate);
        }
    }

    candidates
        .into_iter()
        .find(|p| p.join("manifest.json").is_file() && p.join("skin").join("fea-27").is_dir())
}

fn to_local(root: &Path, rel: &str) -> PathBuf {
    rel.split('/').fold(root.to_path_buf(), |p, seg| p.join(seg))
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn guard_constant_is_64_hex_chars() {
        assert_eq!(GUARD_EXPECTED_SHA256.len(), 64);
        assert!(util::is_sha256(GUARD_EXPECTED_SHA256));
    }

    #[test]
    fn repo_stadium_city_uss_matches_guard_if_present() {
        let manifest_dir = Path::new(env!("CARGO_MANIFEST_DIR"));
        let repo_guard = manifest_dir
            .join("..")
            .join("..")
            .join("..")
            .join("src")
            .join("styles")
            .join("modules")
            .join("stadium-city.uss");
        if repo_guard.is_file() {
            assert!(
                verify_guard_file(&repo_guard),
                "D:\\Fea Skin\\src\\styles\\modules\\stadium-city.uss must match guard SHA-256"
            );
        }
    }
}
