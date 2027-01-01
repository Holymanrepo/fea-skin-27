//! Desktop shortcut / launcher creation across Windows, Linux, and macOS.

use std::fs;
use std::path::{Path, PathBuf};

use crate::error::{Error, IoContext, Result};
use crate::guard;
use crate::Platform;

pub fn default_shortcut_path(platform: Platform) -> Option<PathBuf> {
    let home = dirs::home_dir()?;
    match platform {
        Platform::Win => Some(
            dirs::desktop_dir()
                .unwrap_or_else(|| home.join("Desktop"))
                .join("FEA-27 Companion.lnk"),
        ),
        Platform::Linux => {
            let desktop = dirs::desktop_dir().unwrap_or_else(|| home.join("Desktop"));
            if desktop.is_dir() {
                Some(desktop.join("FEA-27 Companion.desktop"))
            } else {
                Some(home.join(".local/share/applications/fea-27-companion.desktop"))
            }
        }
        Platform::Mac => Some(
            dirs::desktop_dir()
                .unwrap_or_else(|| home.join("Desktop"))
                .join("FEA-27 Companion"),
        ),
    }
}

pub fn create_shortcut(platform: Platform, target_exe: &Path) -> Result<PathBuf> {
    let link_path = default_shortcut_path(platform)
        .ok_or_else(|| Error::other("Could not resolve desktop shortcut path."))?;

    match platform {
        Platform::Win => {
            let work_dir = target_exe
                .parent()
                .map(|p| p.to_string_lossy().into_owned())
                .unwrap_or_default();
            let ps_escape = |s: &str| s.replace('\'', "''");
            let script = format!(
                "$ws = New-Object -ComObject WScript.Shell; \
                 $sc = $ws.CreateShortcut('{}'); \
                 $sc.TargetPath = '{}'; \
                 $sc.WorkingDirectory = '{}'; \
                 $sc.Description = 'FEA-27 Companion ({})'; \
                 $sc.IconLocation = '{},0'; \
                 $sc.Save()",
                ps_escape(&link_path.to_string_lossy()),
                ps_escape(&target_exe.to_string_lossy()),
                ps_escape(&work_dir),
                guard::CONTACT,
                ps_escape(&target_exe.to_string_lossy()),
            );
            let output = std::process::Command::new("powershell.exe")
                .args(["-NoProfile", "-NonInteractive", "-Command", &script])
                .output()
                .ctx(|| "Failed to invoke powershell.exe for shortcut creation".to_string())?;
            if !output.status.success() {
                let err = String::from_utf8_lossy(&output.stderr);
                return Err(Error::other(format!(
                    "Desktop shortcut creation failed: {}",
                    err.trim()
                )));
            }
            Ok(link_path)
        }
        Platform::Linux => {
            let home = dirs::home_dir()
                .ok_or_else(|| Error::other("Could not locate Linux home directory."))?;
            let app_entry = home.join(".local/share/applications/fea-27-companion.desktop");
            let content = format!(
                "[Desktop Entry]\n\
                 Type=Application\n\
                 Name=FEA-27 Companion\n\
                 Comment=FEA Skin 27 Installer & Club Theme Switcher ({})\n\
                 Exec=\"{}\"\n\
                 Terminal=false\n\
                 Categories=Utility;Game;\n",
                guard::CONTACT,
                target_exe.display()
            );
            if let Some(parent) = app_entry.parent() {
                fs::create_dir_all(parent)
                    .ctx(|| format!("Could not create {}", parent.display()))?;
            }
            fs::write(&app_entry, &content)
                .ctx(|| format!("Could not write {}", app_entry.display()))?;
            #[cfg(unix)]
            {
                use std::os::unix::fs::PermissionsExt;
                let _ = fs::set_permissions(&app_entry, fs::Permissions::from_mode(0o755));
            }
            if link_path != app_entry && link_path.parent().is_some_and(Path::is_dir) {
                fs::write(&link_path, &content)
                    .ctx(|| format!("Could not write {}", link_path.display()))?;
                #[cfg(unix)]
                {
                    use std::os::unix::fs::PermissionsExt;
                    let _ = fs::set_permissions(&link_path, fs::Permissions::from_mode(0o755));
                }
            }
            Ok(link_path)
        }
        Platform::Mac => {
            let target = target_exe
                .ancestors()
                .find(|p| p.extension().is_some_and(|e| e.eq_ignore_ascii_case("app")))
                .unwrap_or(target_exe);
            if link_path.exists() || fs::symlink_metadata(&link_path).is_ok() {
                let _ = fs::remove_file(&link_path);
            }
            #[cfg(unix)]
            {
                std::os::unix::fs::symlink(target, &link_path).ctx(|| {
                    format!(
                        "Could not create macOS alias symlink {}",
                        link_path.display()
                    )
                })?;
            }
            #[cfg(not(unix))]
            {
                let _ = target;
            }
            Ok(link_path)
        }
    }
}
