//! Detecting a running game, so files are never swapped under it.

use std::path::Path;

const GAME_PROCESS_NAMES: &[&str] = &["fm.exe", "fm", "football manager 27", "fm27.exe"];

/// True when any Football Manager 27 process appears to be running on this machine.
pub fn any_game_running() -> bool {
    game_running_inner(None)
}

/// True when Football Manager 27 looks to be running from `game_root`.
///
/// A matching process whose path cannot be read is treated as running. That
/// is the safe answer: the cost is asking the user to close the game.
pub fn game_running(game_root: &Path) -> bool {
    game_running_inner(Some(game_root))
}

#[cfg(windows)]
fn game_running_inner(game_root: Option<&Path>) -> bool {
    use sysinfo::{ProcessRefreshKind, ProcessesToUpdate, System, UpdateKind};

    let mut system = System::new();
    system.refresh_processes_specifics(
        ProcessesToUpdate::All,
        true,
        ProcessRefreshKind::nothing().with_exe(UpdateKind::Always),
    );
    let root = game_root.map(normalise);
    system.processes().values().any(|process| {
        let name = process.name().to_string_lossy().to_ascii_lowercase();
        if !GAME_PROCESS_NAMES.contains(&name.as_str()) {
            return false;
        }
        match (root.as_ref(), process.exe()) {
            (Some(r), Some(exe)) => normalise(exe).starts_with(r),
            _ => true,
        }
    })
}

#[cfg(target_os = "linux")]
fn game_running_inner(game_root: Option<&Path>) -> bool {
    let Ok(entries) = std::fs::read_dir("/proc") else {
        return false;
    };
    let root = game_root.map(normalise);
    for entry in entries.flatten() {
        let file_name = entry.file_name();
        let pid_str = file_name.to_string_lossy();
        if !pid_str.bytes().all(|b| b.is_ascii_digit()) {
            continue;
        }
        let proc_dir = entry.path();
        let comm = std::fs::read_to_string(proc_dir.join("comm"))
            .unwrap_or_default()
            .trim()
            .to_ascii_lowercase();
        let cmdline_raw = std::fs::read(proc_dir.join("cmdline")).unwrap_or_default();
        let cmdline = String::from_utf8_lossy(&cmdline_raw)
            .replace('\0', " ")
            .to_ascii_lowercase();

        let matches_name = GAME_PROCESS_NAMES.contains(&comm.as_str())
            || cmdline.contains("fm.exe")
            || cmdline.contains("football manager 27");
        if !matches_name {
            continue;
        }
        if let Some(ref r) = root {
            let exe_link = std::fs::read_link(proc_dir.join("exe")).ok();
            let matches_root = exe_link
                .as_deref()
                .map(|p| normalise(p).starts_with(r))
                .unwrap_or(false)
                || cmdline.replace('\\', "/").contains(r.as_str());
            if matches_root || exe_link.is_none() {
                return true;
            }
        } else {
            return true;
        }
    }
    false
}

#[cfg(target_os = "macos")]
fn game_running_inner(game_root: Option<&Path>) -> bool {
    let Ok(output) = std::process::Command::new("/bin/ps")
        .args(["-axo", "comm="])
        .output()
    else {
        return false;
    };
    let text = String::from_utf8_lossy(&output.stdout).to_ascii_lowercase();
    let root = game_root.map(normalise);
    for line in text.lines() {
        let trimmed = line.trim();
        let base = trimmed.rsplit('/').next().unwrap_or(trimmed);
        if GAME_PROCESS_NAMES.contains(&base) || trimmed.contains("football manager 27.app") {
            if let Some(ref r) = root {
                if trimmed.contains(r.as_str()) || !trimmed.starts_with('/') {
                    return true;
                }
            } else {
                return true;
            }
        }
    }
    false
}

#[cfg(not(any(windows, target_os = "linux", target_os = "macos")))]
fn game_running_inner(_game_root: Option<&Path>) -> bool {
    false
}

fn normalise(path: &Path) -> String {
    let resolved = path.canonicalize().unwrap_or_else(|_| path.to_path_buf());
    let text = resolved.to_string_lossy().replace('\\', "/").to_ascii_lowercase();
    text.trim_start_matches("//?/").to_string()
}
