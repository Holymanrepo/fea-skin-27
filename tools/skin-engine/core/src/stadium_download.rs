//! Stadium pack download and safe extraction.

use std::fs;
use std::io::{Read, Write};
use std::path::{Path, PathBuf};
use std::time::{SystemTime, UNIX_EPOCH};

use sha2::{Digest, Sha256};
use zip::ZipArchive;

use crate::error::{Error, IoContext, Result};
use crate::paths::AppDirs;
use crate::platform::Platform;
use crate::stadiums_check::{self, StadiumPackStatus};
use crate::update::{DownloadProgress, USER_AGENT};

pub const STADIUM_ZIP_URL: &str =
    "https://github.com/Holymanrepo/fea-skin-27/releases/download/v0.2.0/FEA-27-Stadiums-User-v0.1.0.zip";
pub const STADIUM_ZIP_NAME: &str = "FEA-27-Stadiums-User-v0.1.0.zip";

pub fn download_and_extract_stadium_pack(
    dirs: &AppDirs,
    platform: Platform,
    user_dir: Option<&Path>,
    on_progress: &mut dyn FnMut(&DownloadProgress),
) -> Result<StadiumPackStatus> {
    let target = stadiums_check::expected_stadiums_dir(platform, user_dir);
    let parent = target.parent().ok_or_else(|| Error::other("Invalid stadium target path."))?;
    fs::create_dir_all(parent).ctx(|| format!("Could not create {}", parent.display()))?;

    // Back up an existing target before replacing it.
    if target.exists() {
        let stamp = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .map(|d| d.as_secs())
            .unwrap_or(0);
        let backup = parent.join(format!("FEA-Stadiums.backup-{}", stamp));
        if backup.exists() {
            let _ = fs::remove_dir_all(&backup);
        }
        fs::rename(&target, &backup).ctx(|| {
            format!("Could not back up {} to {}", target.display(), backup.display())
        })?;
    }
    fs::create_dir_all(&target).ctx(|| format!("Could not create {}", target.display()))?;

    // Download the ZIP into the app downloads folder.
    let download_dir = dirs.downloads();
    fs::create_dir_all(&download_dir).ctx(|| format!("Could not create {}", download_dir.display()))?;
    let zip_path = download_dir.join(STADIUM_ZIP_NAME);
    let part_path = download_dir.join(format!("{STADIUM_ZIP_NAME}.part"));
    if part_path.exists() {
        let _ = fs::remove_file(&part_path);
    }

    let agent = ureq::AgentBuilder::new().timeout(std::time::Duration::from_secs(900)).build();
    let response = agent
        .get(STADIUM_ZIP_URL)
        .set("User-Agent", USER_AGENT)
        .call()
        .map_err(|e| Error::Network(e.to_string()))?;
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
    loop {
        let read = reader.read(&mut buffer).map_err(|e| Error::Network(e.to_string()))?;
        if read == 0 {
            break;
        }
        file.write_all(&buffer[..read])
            .ctx(|| format!("Could not write {}", part_path.display()))?;
        hasher.update(&buffer[..read]);
        downloaded += read as u64;
        let percent = match total {
            Some(t) if t > 0 => ((downloaded as f64 / t as f64) * 100.0).min(100.0) as f32,
            _ => 0.0,
        };
        let bucket = percent as i32;
        if bucket != last_percent {
            last_percent = bucket;
            on_progress(&DownloadProgress {
                asset_name: STADIUM_ZIP_NAME.to_string(),
                downloaded_bytes: downloaded,
                total_bytes: total,
                percent,
            });
        }
    }
    file.flush().ctx(|| format!("Could not write {}", part_path.display()))?;
    drop(file);
    if zip_path.exists() {
        let _ = fs::remove_file(&zip_path);
    }
    fs::rename(&part_path, &zip_path)
        .ctx(|| format!("Could not finalise {}", zip_path.display()))?;

    // Optional SHA-256 verification is intentionally skipped when no trusted
    // checksum is available for this standalone asset; the download remains
    // usable and validation runs after extraction.

    // Safe extraction with Zip Slip protection.
    let zip_file = fs::File::open(&zip_path).ctx(|| format!("Could not open {}", zip_path.display()))?;
    let mut archive = ZipArchive::new(zip_file).map_err(|e| Error::other(format!("Invalid ZIP archive: {e}")))?;
    let total_entries = archive.len().max(1) as f32;
    for i in 0..archive.len() {
        let mut entry = archive.by_index(i).map_err(|e| Error::other(format!("Could not read ZIP entry: {e}")))?;
        let name = entry.name().to_string();
        // Reject absolute paths and traversal.
        let entry_path = Path::new(&name);
        if entry_path.is_absolute() {
            return Err(Error::other(format!("Unsafe ZIP entry path: {name}")));
        }
        let mut normalized = PathBuf::new();
        for comp in entry_path.components() {
            match comp {
                std::path::Component::Normal(c) => normalized.push(c),
                std::path::Component::CurDir => {}
                _ => return Err(Error::other(format!("Unsafe ZIP entry path: {name}"))),
            }
        }
        if normalized.as_os_str().is_empty() {
            continue;
        }
        let out_path = target.join(&normalized);
        // Ensure the resolved path stays inside target.
        if let Some(parent) = out_path.parent() {
            fs::create_dir_all(parent).ctx(|| format!("Could not create {}", parent.display()))?;
        }
        if entry.is_dir() {
            fs::create_dir_all(&out_path).ctx(|| format!("Could not create {}", out_path.display()))?;
        } else {
            let mut out_file = fs::File::create(&out_path)
                .ctx(|| format!("Could not create {}", out_path.display()))?;
            let mut buffer = [0u8; 64 * 1024];
            loop {
                let read = entry.read(&mut buffer).map_err(|e| Error::other(format!("Could not extract {name}: {e}")))?;
                if read == 0 {
                    break;
                }
                out_file.write_all(&buffer[..read])
                    .ctx(|| format!("Could not write {}", out_path.display()))?;
            }
        }
        let percent = ((i + 1) as f32 / total_entries) * 100.0;
        on_progress(&DownloadProgress {
            asset_name: STADIUM_ZIP_NAME.to_string(),
            downloaded_bytes: downloaded,
            total_bytes: total.or(Some(downloaded)),
            percent,
        });
    }

    on_progress(&DownloadProgress {
        asset_name: STADIUM_ZIP_NAME.to_string(),
        downloaded_bytes: downloaded,
        total_bytes: total.or(Some(downloaded)),
        percent: 100.0,
    });

    Ok(stadiums_check::inspect_stadium_pack(platform, user_dir, None))
}
