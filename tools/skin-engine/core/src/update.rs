//! Version check and on-demand release asset download.
//!
//! Scope is intentionally limited: this module only reads the public GitHub
//! Releases API for the single latest release and, when the user clicks
//! Download, downloads one archive plus `SHA256SUMS.txt` into the app's own
//! `downloads` folder. It never extracts, installs or touches `skins/fea-27`.

use std::fs;
use std::io::{Read, Write};
use std::path::{Path, PathBuf};
use std::time::Duration;

use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};

use crate::error::{Error, IoContext, Result};
use crate::paths::AppDirs;
use crate::platform::Platform;

pub const REPO_OWNER: &str = "Holymanrepo";
pub const REPO_NAME: &str = "fea-skin-27";
pub const LATEST_RELEASE_API: &str =
    "https://api.github.com/repos/Holymanrepo/fea-skin-27/releases/latest";
pub const RELEASES_PAGE: &str = "https://github.com/Holymanrepo/fea-skin-27/releases";
pub const CHECKSUM_ASSET_NAME: &str = "SHA256SUMS.txt";

/// Network timeout for the single version-check request.
pub const CHECK_TIMEOUT: Duration = Duration::from_secs(10);
/// Connect timeout for asset downloads.
pub const DOWNLOAD_CONNECT_TIMEOUT: Duration = Duration::from_secs(10);
/// Overall budget for one asset download.
pub const DOWNLOAD_TIMEOUT: Duration = Duration::from_secs(900);
pub const USER_AGENT: &str = "FEA-27-Companion";

pub const STATUS_UPDATE: &str = "update";
pub const STATUS_UP_TO_DATE: &str = "upToDate";
pub const STATUS_RATE_LIMITED: &str = "rateLimited";
pub const STATUS_NETWORK_ERROR: &str = "networkError";
pub const STATUS_ERROR: &str = "error";

/// Information about a newer release shown in the UI.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ReleaseInfo {
    pub tag_name: String,
    pub version: String,
    pub title: String,
    pub short_summary: String,
    pub html_url: String,
    pub asset_name: String,
    pub download_url: String,
    pub sha256sums_url: String,
}

/// Outcome of `check_latest_release`. Network or rate-limit problems are
/// reported in `status`/`message` instead of failing the whole application.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct ReleaseCheck {
    pub current_version: String,
    pub latest_version: Option<String>,
    pub status: String,
    pub message: Option<String>,
    pub release: Option<ReleaseInfo>,
}

/// Progress event emitted while an update archive is downloading.
#[derive(Debug, Clone, PartialEq, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct DownloadProgress {
    pub asset_name: String,
    pub downloaded_bytes: u64,
    pub total_bytes: Option<u64>,
    pub percent: f32,
}

/// Result of a verified update download. Nothing has been installed.
#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct DownloadResult {
    pub asset_name: String,
    pub path: String,
    pub bytes: u64,
    pub sha256: String,
    pub expected_sha256: String,
    pub verified: bool,
    pub game_running: bool,
}

/// Package name of the per-platform release ZIP for a version.
///
/// This is the canonical release-contract name (no leading `v` in the asset
/// name, `macos-universal` for macOS). `parse_sha256sums` and
/// `pick_asset_url` still accept the legacy `v` and `macos` aliases.
pub fn asset_name(platform: Platform, version: &str) -> String {
    let suffix = match platform {
        Platform::Win => "windows-x64",
        Platform::Linux => "linux-x64",
        Platform::Mac => "macos-universal",
    };
    format!("FEA-27-Companion-{}-{suffix}.zip", normalize_version(version))
}

/// `v0.3.3` -> `0.3.3`.
pub fn normalize_version(raw: &str) -> String {
    raw.trim().trim_start_matches(['v', 'V']).to_string()
}

/// Returns the normalized latest version when it is strictly newer than
/// `current`, or `None` when the app is up to date (or a version is unreadable).
pub fn newer_version(current: &str, latest: &str) -> Option<String> {
    let current = semver::Version::parse(&normalize_version(current)).ok()?;
    let latest = semver::Version::parse(&normalize_version(latest)).ok()?;
    if latest > current {
        Some(latest.to_string())
    } else {
        None
    }
}

fn clean_markdown(line: &str) -> String {
    let mut text = line.replace("**", "").replace("__", "").replace('`', "");
    text = text.replace("*", "");
    text.split_whitespace().collect::<Vec<_>>().join(" ")
}

fn shorten(text: &str, max_chars: usize) -> String {
    if text.chars().count() <= max_chars {
        return text.to_string();
    }
    let mut out: String = String::new();
    for ch in text.chars() {
        if out.chars().count() >= max_chars {
            break;
        }
        out.push(ch);
    }
    if let Some(idx) = out.rfind(' ') {
        out.truncate(idx);
    }
    format!("{}…", out.trim_end())
}

/// First 2-3 plain prose lines of the release body, before any SHA table.
pub fn extract_short_summary(body: &str) -> String {
    let mut lines: Vec<String> = Vec::new();
    for raw in body.lines() {
        let line = raw.trim();
        if line.is_empty() {
            continue;
        }
        let first = line.chars().next().unwrap_or(' ');
        if matches!(first, '#' | '|' | '>' | '!' | '_') {
            continue;
        }
        // Markdown list bullets and horizontal rules are skipped; `**bold**` is kept.
        if line.starts_with("- ") || line.starts_with("* ") || line.starts_with("+ ")
            || line.chars().all(|c| matches!(c, '-' | '*' | '_' | ' '))
        {
            continue;
        }
        // Contact / packaging metadata lines are not part of the summary.
        let lower = line.to_lowercase();
        if line.contains("@femrealbayrak")
            || lower.starts_with("paket tarihi")
            || lower.starts_with("packaged")
        {
            continue;
        }
        let cleaned = clean_markdown(line);
        if cleaned.is_empty() {
            continue;
        }
        lines.push(cleaned);
        if lines.len() >= 3 {
            break;
        }
    }
    shorten(&lines.join(" "), 320)
}

/// Normalizes asset names so legacy `v` and `macos` aliases compare equal
/// to the canonical release-contract names (`0.3.7`, `macos-universal`).
fn normalize_asset_name(name: &str) -> String {
    name.trim()
        .replace("Companion-v", "Companion-")
        .replace("Companion-V", "Companion-")
        .replace("macos-universal", "macos")
        .replace("macOS-universal", "macos")
        .to_ascii_lowercase()
}

/// Reads the expected hash of `asset_name` from a `SHA256SUMS.txt` text.
/// Accepts `hash *name`, `hash  name` and `hash name`.
/// Asset names are matched case-insensitively on the `v` prefix so that
/// `FEA-27-Companion-v0.3.5-...zip` and `FEA-27-Companion-0.3.5-...zip`
/// are treated as the same key.
pub fn parse_sha256sums(text: &str, asset_name: &str) -> Option<String> {
    let wanted = normalize_asset_name(asset_name);
    for line in text.lines() {
        let trimmed = line.trim();
        if trimmed.is_empty() || trimmed.starts_with('#') {
            continue;
        }
        let mut parts = trimmed.split_whitespace();
        let Some(hash) = parts.next() else { continue };
        if hash.len() != 64 || !hash.bytes().all(|b| b.is_ascii_hexdigit()) {
            continue;
        }
        let Some(name) = parts.next() else { continue };
        let name = name.trim_start_matches('*');
        if normalize_asset_name(name) == wanted {
            return Some(hash.to_ascii_lowercase());
        }
    }
    None
}

fn release_asset_url(tag: &str, asset: &str) -> String {
    format!(
        "https://github.com/{REPO_OWNER}/{REPO_NAME}/releases/download/{tag}/{asset}"
    )
}

fn pick_asset_url(assets: &[serde_json::Value], name: &str, tag: &str) -> String {
    let wanted = normalize_asset_name(name);
    assets
        .iter()
        .find(|asset| {
            asset
                .get("name")
                .and_then(|v| v.as_str())
                .map(normalize_asset_name)
                .as_deref()
                == Some(wanted.as_str())
        })
        .and_then(|asset| asset.get("browser_download_url").and_then(|v| v.as_str()))
        .map(|v| v.to_string())
        .unwrap_or_else(|| release_asset_url(tag, name))
}

/// Pure evaluation of a GitHub `releases/latest` JSON body.
pub fn evaluate_release_json(current_version: &str, platform: Platform, body: &str) -> ReleaseCheck {
    let normalized_current = normalize_version(current_version);
    let Ok(json) = serde_json::from_str::<serde_json::Value>(body) else {
        return ReleaseCheck {
            current_version: normalized_current,
            latest_version: None,
            status: STATUS_ERROR.to_string(),
            message: Some("The release information could not be read. Try again later.".to_string()),
            release: None,
        };
    };

    let tag_name = json
        .get("tag_name")
        .and_then(|v| v.as_str())
        .unwrap_or_default()
        .trim()
        .to_string();
    if tag_name.is_empty() {
        return ReleaseCheck {
            current_version: normalized_current,
            latest_version: None,
            status: STATUS_ERROR.to_string(),
            message: Some("The release information did not include a version. Try again later.".to_string()),
            release: None,
        };
    }

    let latest_version = normalize_version(&tag_name);
    let title = json
        .get("name")
        .and_then(|v| v.as_str())
        .map(|v| v.trim())
        .filter(|v| !v.is_empty())
        .unwrap_or(tag_name.as_str())
        .to_string();
    let html_url = json
        .get("html_url")
        .and_then(|v| v.as_str())
        .filter(|v| !v.is_empty())
        .map(|v| v.to_string())
        .unwrap_or_else(|| format!("{RELEASES_PAGE}/tag/{tag_name}"));
    let release_body = json.get("body").and_then(|v| v.as_str()).unwrap_or_default();
    let assets = json
        .get("assets")
        .and_then(|v| v.as_array())
        .cloned()
        .unwrap_or_default();

    let Some(_) = newer_version(&normalized_current, &latest_version) else {
        return ReleaseCheck {
            current_version: normalized_current,
            latest_version: Some(latest_version),
            status: STATUS_UP_TO_DATE.to_string(),
            message: None,
            release: None,
        };
    };

    let asset = asset_name(platform, &latest_version);
    let download_url = pick_asset_url(&assets, &asset, &tag_name);
    let sha256sums_url = pick_asset_url(&assets, CHECKSUM_ASSET_NAME, &tag_name);

    ReleaseCheck {
        current_version: normalized_current,
        latest_version: Some(latest_version.clone()),
        status: STATUS_UPDATE.to_string(),
        message: None,
        release: Some(ReleaseInfo {
            tag_name,
            version: latest_version,
            title,
            short_summary: extract_short_summary(release_body),
            html_url,
            asset_name: asset,
            download_url,
            sha256sums_url,
        }),
    }
}

fn rate_limited(code: u16) -> ReleaseCheck {
    ReleaseCheck {
        current_version: normalize_version(env!("CARGO_PKG_VERSION")),
        latest_version: None,
        status: STATUS_RATE_LIMITED.to_string(),
        message: Some(format!(
            "GitHub rate limit reached (HTTP {code}). Try again later or open the release page."
        )),
        release: None,
    }
}

fn network_error(detail: impl std::fmt::Display) -> ReleaseCheck {
    ReleaseCheck {
        current_version: normalize_version(env!("CARGO_PKG_VERSION")),
        latest_version: None,
        status: STATUS_NETWORK_ERROR.to_string(),
        message: Some(format!(
            "Could not reach the release server ({detail}). Check your connection and try again."
        )),
        release: None,
    }
}

fn http_status_error(code: u16) -> ReleaseCheck {
    if code == 403 || code == 429 {
        return rate_limited(code);
    }
    ReleaseCheck {
        current_version: normalize_version(env!("CARGO_PKG_VERSION")),
        latest_version: None,
        status: STATUS_NETWORK_ERROR.to_string(),
        message: Some(format!(
            "The release server answered with HTTP {code}. Try again later."
        )),
        release: None,
    }
}

/// Performs the single GitHub Releases API request (10 second timeout).
pub fn check_latest_release(current_version: &str, platform: Platform) -> ReleaseCheck {
    let agent = ureq::AgentBuilder::new().timeout(CHECK_TIMEOUT).build();
    let response = agent
        .get(LATEST_RELEASE_API)
        .set("User-Agent", USER_AGENT)
        .set("Accept", "application/vnd.github+json")
        .call();
    match response {
        Ok(resp) => match resp.into_string() {
            Ok(body) => {
                let mut result = evaluate_release_json(current_version, platform, &body);
                if result.status == STATUS_ERROR {
                    result.current_version = normalize_version(current_version);
                }
                result
            }
            Err(error) => network_error(error),
        },
        Err(ureq::Error::Status(code, _)) => {
            let mut result = http_status_error(code);
            result.current_version = normalize_version(current_version);
            result
        }
        Err(ureq::Error::Transport(transport)) => {
            let mut result = network_error(transport);
            result.current_version = normalize_version(current_version);
            result
        }
    }
}

fn validate_asset_name(asset_name: &str) -> Result<()> {
    let trimmed = asset_name.trim();
    if trimmed.is_empty()
        || trimmed.len() > 180
        || trimmed != asset_name
        || trimmed.contains('/')
        || trimmed.contains('\\')
        || trimmed.contains("..")
        || trimmed == "."
    {
        return Err(Error::other("The update file name is not valid."));
    }
    Ok(())
}

fn validate_download_url(url: &str) -> Result<()> {
    let parsed = url::Url::parse(url)
        .map_err(|_| Error::other("The update download link is not valid."))?;
    if parsed.scheme() != "https" || !parsed.username().is_empty() || parsed.password().is_some() {
        return Err(Error::other("The update download link is not allowed."));
    }
    let host = parsed.host_str().unwrap_or_default();
    let allowed = host == "github.com"
        || host == "api.github.com"
        || host == "github-releases.githubusercontent.com"
        || host.ends_with(".githubusercontent.com");
    if !allowed {
        return Err(Error::other("The update download link is not allowed."));
    }
    Ok(())
}

fn sha256_file_hex(path: &Path) -> Result<String> {
    let mut file = fs::File::open(path)
        .ctx(|| format!("Could not read {}", path.display()))?;
    let mut hasher = Sha256::new();
    let mut buffer = [0u8; 64 * 1024];
    loop {
        let read = file
            .read(&mut buffer)
            .ctx(|| format!("Could not read {}", path.display()))?;
        if read == 0 {
            break;
        }
        hasher.update(&buffer[..read]);
    }
    Ok(hex::encode(hasher.finalize()))
}

/// Downloads `asset_name` from `download_url` into `<app dir>/downloads`,
/// verifying it against `sha256sums_url` (`SHA256SUMS.txt`).
///
/// The file is written as `<asset_name>.part` first and only renamed into
/// place after the SHA-256 matches. A mismatch deletes the partial file.
pub fn download_release_asset(
    dirs: &AppDirs,
    asset_name: &str,
    download_url: &str,
    sha256sums_url: &str,
    on_progress: &mut dyn FnMut(&DownloadProgress),
) -> Result<DownloadResult> {
    validate_asset_name(asset_name)?;
    validate_download_url(download_url)?;
    validate_download_url(sha256sums_url)?;

    let check_agent = ureq::AgentBuilder::new().timeout(CHECK_TIMEOUT).build();
    let checksum_text = match check_agent
        .get(sha256sums_url)
        .set("User-Agent", USER_AGENT)
        .call()
    {
        Ok(resp) => resp
            .into_string()
            .map_err(|e| Error::Network(format!("SHA256SUMS.txt could not be read: {e}")))?,
        Err(ureq::Error::Status(code, _)) => {
            return Err(Error::Network(format!(
                "SHA256SUMS.txt could not be downloaded (HTTP {code})"
            )))
        }
        Err(ureq::Error::Transport(transport)) => {
            return Err(Error::Network(transport.to_string()))
        }
    };
    let expected = parse_sha256sums(&checksum_text, asset_name).ok_or_else(|| {
        Error::other(format!("{asset_name} is not listed in SHA256SUMS.txt."))
    })?;

    let dir = dirs.downloads();
    fs::create_dir_all(&dir).ctx(|| format!("Could not create {}", dir.display()))?;
    let final_path = dir.join(asset_name);
    let part_path = dir.join(format!("{asset_name}.part"));
    if part_path.exists() {
        let _ = fs::remove_file(&part_path);
    }

    let agent = ureq::AgentBuilder::new()
        .timeout_connect(DOWNLOAD_CONNECT_TIMEOUT)
        .timeout(DOWNLOAD_TIMEOUT)
        .build();
    let response = match agent.get(download_url).set("User-Agent", USER_AGENT).call() {
        Ok(resp) => resp,
        Err(ureq::Error::Status(code, _)) => {
            return Err(Error::Network(format!(
                "Download server answered with HTTP {code}"
            )))
        }
        Err(ureq::Error::Transport(transport)) => {
            return Err(Error::Network(transport.to_string()))
        }
    };
    let total = response
        .header("Content-Length")
        .and_then(|v| v.parse::<u64>().ok());

    let mut file = fs::File::create(&part_path)
        .ctx(|| format!("Could not create {}", part_path.display()))?;
    let mut reader = response.into_reader();
    let mut hasher = Sha256::new();
    let mut buffer = [0u8; 64 * 1024];
    let mut downloaded: u64 = 0;
    let mut last_percent: i32 = -1;
    let mut last_bytes: u64 = 0;
    on_progress(&DownloadProgress {
        asset_name: asset_name.to_string(),
        downloaded_bytes: 0,
        total_bytes: total,
        percent: 0.0,
    });

    loop {
        let read = match reader.read(&mut buffer) {
            Ok(n) => n,
            Err(error) => {
                drop(file);
                let _ = fs::remove_file(&part_path);
                return Err(Error::Network(format!(
                    "Download interrupted: {error}"
                )));
            }
        };
        if read == 0 {
            break;
        }
        if let Err(error) = file.write_all(&buffer[..read]) {
            drop(file);
            let _ = fs::remove_file(&part_path);
            return Err(Error::Io {
                context: format!("Could not write {}", part_path.display()),
                source: error,
            });
        }
        hasher.update(&buffer[..read]);
        downloaded += read as u64;
        let percent = match total {
            Some(t) if t > 0 => ((downloaded as f64 / t as f64) * 100.0).min(100.0) as f32,
            _ => 0.0,
        };
        let bucket = percent as i32;
        // Throttle events: one per whole percent (or every 512 KiB when the
        // size is unknown) so the UI stays responsive.
        let should_emit = match total {
            Some(_) => bucket != last_percent,
            None => downloaded.saturating_sub(last_bytes) >= 512 * 1024,
        };
        if should_emit {
            last_percent = bucket;
            last_bytes = downloaded;
            on_progress(&DownloadProgress {
                asset_name: asset_name.to_string(),
                downloaded_bytes: downloaded,
                total_bytes: total,
                percent,
            });
        }
    }
    if downloaded != last_bytes {
        on_progress(&DownloadProgress {
            asset_name: asset_name.to_string(),
            downloaded_bytes: downloaded,
            total_bytes: total.or(Some(downloaded)),
            percent: 100.0,
        });
    }
    file.flush().ctx(|| format!("Could not write {}", part_path.display()))?;
    drop(file);

    let actual = hex::encode(hasher.finalize());
    if actual != expected {
        let _ = fs::remove_file(&part_path);
        return Err(Error::HashMismatch {
            name: asset_name.to_string(),
            expected,
            actual,
        });
    }

    if final_path.exists() {
        let _ = fs::remove_file(&final_path);
    }
    fs::rename(&part_path, &final_path)
        .ctx(|| format!("Could not finalise {}", final_path.display()))?;

    on_progress(&DownloadProgress {
        asset_name: asset_name.to_string(),
        downloaded_bytes: downloaded,
        total_bytes: total.or(Some(downloaded)),
        percent: 100.0,
    });

    // Re-read the finished file so the reported hash is the on-disk value.
    let disk_hash = sha256_file_hex(&final_path)?;
    if disk_hash != expected {
        let _ = fs::remove_file(&final_path);
        return Err(Error::HashMismatch {
            name: asset_name.to_string(),
            expected,
            actual: disk_hash,
        });
    }

    Ok(DownloadResult {
        asset_name: asset_name.to_string(),
        path: final_path.to_string_lossy().to_string(),
        bytes: downloaded,
        sha256: disk_hash,
        expected_sha256: expected,
        verified: true,
        game_running: crate::process::any_game_running(),
    })
}

/// Path where an asset would be saved (used for tests and UI hints).
pub fn download_path(dirs: &AppDirs, asset_name: &str) -> PathBuf {
    dirs.downloads().join(asset_name)
}

/// Validates that a file is a non-empty Windows PE executable.
pub fn validate_windows_executable(path: &Path) -> Result<()> {
    let metadata = fs::metadata(path)
        .ctx(|| format!("Could not stat {}", path.display()))?;
    if metadata.len() == 0 {
        return Err(Error::other(format!(
            "{} is empty (0 bytes).",
            path.display()
        )));
    }
    let mut file = fs::File::open(path)
        .ctx(|| format!("Could not open {}", path.display()))?;
    let mut header = [0u8; 2];
    file.read_exact(&mut header)
        .ctx(|| format!("Could not read PE header from {}", path.display()))?;
    if header != [0x4D, 0x5A] {
        return Err(Error::other(format!(
            "{} is not a valid Windows executable (missing MZ header).",
            path.display()
        )));
    }
    Ok(())
}

/// Extracts the Companion `.exe` entry from a Companion zip into a temp file
/// and validates it as a Windows PE executable.
///
/// Preference order: an `.exe` whose name contains `fea-27-companion`
/// (including a `-setup.exe` variant), then any `.exe` that is not the CLI
/// helper `fea-cli.exe`, then the first `.exe` entry.
pub fn extract_windows_exe_from_zip(zip_path: &Path) -> Result<PathBuf> {
    let file = fs::File::open(zip_path)
        .ctx(|| format!("Could not open {}", zip_path.display()))?;
    let mut archive = zip::ZipArchive::new(file)
        .map_err(|e| Error::other(format!("{} is not a valid zip archive: {e}", zip_path.display())))?;
    let mut companion_index: Option<usize> = None;
    let mut fallback_index: Option<usize> = None;
    let mut first_index: Option<usize> = None;
    for i in 0..archive.len() {
        let entry = archive
            .by_index(i)
            .map_err(|e| Error::other(format!("Could not read zip entry {i}: {e}")))?;
        let name = entry.name();
        let lower = name.to_ascii_lowercase();
        if !lower.ends_with(".exe") {
            continue;
        }
        if first_index.is_none() {
            first_index = Some(i);
        }
        if lower.contains("fea-27-companion") {
            companion_index = Some(i);
            break;
        }
        if fallback_index.is_none() && !lower.ends_with("fea-cli.exe") {
            fallback_index = Some(i);
        }
    }
    let idx = companion_index
        .or(fallback_index)
        .or(first_index)
        .ok_or_else(|| {
            Error::other(format!(
                "No .exe entry found inside {}.",
                zip_path.display()
            ))
        })?;
    let mut entry = archive
        .by_index(idx)
        .map_err(|e| Error::other(format!("Could not read zip entry {idx}: {e}")))?;
    let out_path = std::env::temp_dir().join("fea-companion-update.exe");
    if out_path.exists() {
        let _ = fs::remove_file(&out_path);
    }
    let mut out_file = fs::File::create(&out_path)
        .ctx(|| format!("Could not create {}", out_path.display()))?;
    std::io::copy(&mut entry, &mut out_file)
        .ctx(|| format!("Could not extract {}", entry.name()))?;
    out_file.flush().ctx(|| format!("Could not flush {}", out_path.display()))?;
    drop(out_file);
    validate_windows_executable(&out_path)?;
    Ok(out_path)
}

#[cfg(test)]
mod tests {
    use super::*;

    const SAMPLE_BODY: &str = "# FEA-27 Companion v0.3.4\n\n**X: @femrealbayrak** · Football Manager 27\n\n**Grafik Düzeltmeleri**\nPaket tarihi: 2026-12-30\n\n---\n\n## Türkçe\n\nv0.3.4 alt bar düzeltmesi.\n\n| Dosya | SHA-256 |\n|---|---|\n| a.zip | abc |\n";

    #[test]
    fn asset_names_match_platform_spec() {
        assert_eq!(asset_name(Platform::Win, "v0.3.7"), "FEA-27-Companion-0.3.7-windows-x64.zip");
        assert_eq!(asset_name(Platform::Mac, "0.3.7"), "FEA-27-Companion-0.3.7-macos-universal.zip");
        assert_eq!(asset_name(Platform::Linux, "v0.3.7"), "FEA-27-Companion-0.3.7-linux-x64.zip");
    }

    #[test]
    fn legacy_v_and_macos_aliases_still_match() {
        let hash = "c".repeat(64);
        let legacy = format!("{hash}  FEA-27-Companion-v0.3.7-macos.zip\n");
        let canonical = format!("{hash}  FEA-27-Companion-0.3.7-macos-universal.zip\n");
        assert_eq!(
            parse_sha256sums(&legacy, "FEA-27-Companion-0.3.7-macos-universal.zip"),
            Some(hash.clone())
        );
        assert_eq!(
            parse_sha256sums(&canonical, "FEA-27-Companion-v0.3.7-macos.zip"),
            Some(hash)
        );
    }

    #[test]
    fn release_json_with_canonical_names_selects_macos_universal() {
        let body = serde_json::json!({
            "tag_name": "v0.3.7",
            "name": "FEA Skin 27 v0.3.7",
            "html_url": "https://github.com/Holymanrepo/fea-skin-27/releases/tag/v0.3.7",
            "body": SAMPLE_BODY,
            "assets": [
                {"name": "FEA-27-Companion-0.3.7-macos-universal.zip", "browser_download_url": "https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.3.7/FEA-27-Companion-0.3.7-macos-universal.zip"},
                {"name": "SHA256SUMS.txt", "browser_download_url": "https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.3.7/SHA256SUMS.txt"}
            ]
        })
        .to_string();
        let result = evaluate_release_json("0.3.6", Platform::Mac, &body);
        let release = result.release.expect("release info");
        assert_eq!(release.asset_name, "FEA-27-Companion-0.3.7-macos-universal.zip");
        assert!(release.download_url.ends_with("FEA-27-Companion-0.3.7-macos-universal.zip"));
    }

    #[test]
    fn checksum_parser_accepts_v_and_non_v_asset_names() {
        let hash = "a".repeat(64);
        let text = format!("{hash} *FEA-27-Companion-v0.3.5-windows-x64.zip\n", );
        assert_eq!(
            parse_sha256sums(&text, "FEA-27-Companion-0.3.5-windows-x64.zip"),
            Some(hash.clone())
        );
        assert_eq!(
            parse_sha256sums(&text, "FEA-27-Companion-v0.3.5-windows-x64.zip"),
            Some(hash)
        );
    }

    #[test]
    fn checksum_parser_accepts_macos_aliases() {
        let hash = "b".repeat(64);
        let text = format!("{hash} *FEA-27-Companion-v0.3.5-macos-universal.zip\n", );
        assert_eq!(
            parse_sha256sums(&text, "FEA-27-Companion-v0.3.5-macos.zip"),
            Some(hash.clone())
        );
        assert_eq!(
            parse_sha256sums(&text, "FEA-27-Companion-0.3.5-macos-universal.zip"),
            Some(hash)
        );
    }

    #[test]
    fn newer_version_compares_semver() {
        assert_eq!(newer_version("0.3.3", "v0.3.4"), Some("0.3.4".to_string()));
        assert_eq!(newer_version("0.3.3", "v0.3.3"), None);
        assert_eq!(newer_version("0.3.3", "v0.3.2"), None);
        assert_eq!(newer_version("0.3.3", "not-a-version"), None);
    }

    #[test]
    fn summary_skips_headings_metadata_and_tables() {
        let summary = extract_short_summary(SAMPLE_BODY);
        assert!(summary.contains("Grafik Düzeltmeleri"));
        assert!(summary.contains("v0.3.4 alt bar düzeltmesi."));
        assert!(!summary.contains("@femrealbayrak"));
        assert!(!summary.contains("Paket tarihi"));
        assert!(!summary.contains("abc"));
    }

    #[test]
    fn checksum_lines_parse_in_both_formats() {
        let hash = "a".repeat(64);
        let text = format!("{hash} *FEA-27-Companion-v0.3.4-windows-x64.zip\n{}  other.zip\n", "b".repeat(64));
        assert_eq!(
            parse_sha256sums(&text, "FEA-27-Companion-v0.3.4-windows-x64.zip"),
            Some(hash.clone())
        );
        assert_eq!(
            parse_sha256sums(&text, "FEA-27-Companion-0.3.4-windows-x64.zip"),
            Some(hash)
        );
        assert_eq!(parse_sha256sums(&text, "missing.zip"), None);
    }

    #[test]
    fn validate_windows_executable_accepts_mz_header() {
        let dir = tempfile::tempdir().unwrap();
        let path = dir.path().join("ok.exe");
        std::fs::write(&path, b"MZrest").unwrap();
        assert!(validate_windows_executable(&path).is_ok());
    }

    #[test]
    fn validate_windows_executable_rejects_empty_and_non_pe() {
        let dir = tempfile::tempdir().unwrap();
        let empty = dir.path().join("empty.exe");
        std::fs::write(&empty, b"").unwrap();
        assert!(validate_windows_executable(&empty).is_err());

        let bad = dir.path().join("bad.exe");
        std::fs::write(&bad, b"XXrest").unwrap();
        assert!(validate_windows_executable(&bad).is_err());
    }

    #[test]
    fn extract_windows_exe_from_zip_finds_exe_entry() {
        let dir = tempfile::tempdir().unwrap();
        let zip_path = dir.path().join("companion.zip");
        {
            let file = std::fs::File::create(&zip_path).unwrap();
            let mut zip = zip::ZipWriter::new(file);
            let opts = zip::write::SimpleFileOptions::default();
            zip.start_file("README.md", opts).unwrap();
            zip.write_all(b"# readme").unwrap();
            zip.start_file("fea-cli.exe", opts).unwrap();
            zip.write_all(b"MZcli").unwrap();
            zip.start_file("FEA-27-Companion-0.3.7.exe", opts).unwrap();
            zip.write_all(b"MZcompanion").unwrap();
            zip.finish().unwrap();
        }
        let extracted = extract_windows_exe_from_zip(&zip_path).unwrap();
        assert!(extracted.exists());
        let bytes = std::fs::read(&extracted).unwrap();
        assert_eq!(&bytes[..2], b"MZ");
        assert_eq!(bytes, b"MZcompanion");
    }

    #[test]
    fn release_json_selects_platform_asset_and_checksums() {
        let body = serde_json::json!({
            "tag_name": "v0.3.4",
            "name": "FEA Skin 27 v0.3.4",
            "html_url": "https://github.com/Holymanrepo/fea-skin-27/releases/tag/v0.3.4",
            "body": SAMPLE_BODY,
            "assets": [
                {"name": "FEA-27-Companion-v0.3.4-windows-x64.zip", "browser_download_url": "https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.3.4/FEA-27-Companion-v0.3.4-windows-x64.zip"},
                {"name": "SHA256SUMS.txt", "browser_download_url": "https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.3.4/SHA256SUMS.txt"}
            ]
        })
        .to_string();
        let result = evaluate_release_json("0.3.3", Platform::Win, &body);
        assert_eq!(result.status, STATUS_UPDATE);
        let release = result.release.expect("release info");
        assert_eq!(release.version, "0.3.4");
        assert_eq!(release.title, "FEA Skin 27 v0.3.4");
        assert_eq!(release.asset_name, "FEA-27-Companion-0.3.4-windows-x64.zip");
        assert!(release.download_url.ends_with("FEA-27-Companion-v0.3.4-windows-x64.zip"));
        assert!(release.sha256sums_url.ends_with("SHA256SUMS.txt"));
        assert!(!release.short_summary.is_empty());

        let same = evaluate_release_json("0.3.4", Platform::Win, &body);
        assert_eq!(same.status, STATUS_UP_TO_DATE);
        assert!(same.release.is_none());
    }

    #[test]
    fn invalid_release_json_is_reported_not_panicked() {
        let result = evaluate_release_json("0.3.3", Platform::Linux, "{not json");
        assert_eq!(result.status, STATUS_ERROR);
        assert!(result.release.is_none());
        assert!(result.message.is_some());
    }
}
