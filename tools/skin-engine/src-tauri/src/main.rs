#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

//! Desktop shell for FEA-27 Companion.
//! Delegates all file, bundle delta, snapshot, and 83-club profile work to `fea-core`.

use std::path::PathBuf;
use std::sync::atomic::{AtomicBool, Ordering};
use std::sync::{Arc, Mutex};

use fea_core::discover;
use fea_core::guard;
use fea_core::installer::{self, FullInstallReport, InstallOptions, UninstallReport};
use fea_core::paths::AppDirs;
use fea_core::profiles::{self, ClubProfile};
use fea_core::report::{Context, Progress, Reporter};
use fea_core::restore::{self, RestoreReport};
use fea_core::shortcut;
use fea_core::stadiums_check::{self, StadiumPackStatus};
use fea_core::stadium_download;
use fea_core::state::State;
use fea_core::status::{self, Snapshot};
use fea_core::ui_patch;
use fea_core::update::{self, DownloadProgress, DownloadResult, ReleaseCheck};
use fea_core::{Error, Platform};
use serde::Serialize;
use tauri::{AppHandle, Emitter, Manager};
use tauri_plugin_opener::OpenerExt;

const APP_VERSION: &str = env!("CARGO_PKG_VERSION");

#[derive(Default)]
struct Shared {
    cancel: AtomicBool,
    busy: AtomicBool,
    _guard: Mutex<()>,
}

#[derive(Debug, Serialize)]
struct UiError {
    code: String,
    message: String,
    names: Vec<String>,
}

impl From<Error> for UiError {
    fn from(error: Error) -> Self {
        Self {
            code: error.code().to_string(),
            names: error.names().to_vec(),
            message: error.to_string(),
        }
    }
}

impl UiError {
    fn other(message: impl Into<String>) -> Self {
        Error::other(message).into()
    }
}

type UiResult<T> = Result<T, UiError>;

struct WindowReporter {
    app: AppHandle,
    shared: Arc<Shared>,
}

impl Reporter for WindowReporter {
    fn progress(&self, progress: &Progress) {
        let _ = self.app.emit("engine://progress", progress);
    }

    fn log(&self, line: &str) {
        let _ = self.app.emit("engine://log", line);
    }

    fn cancelled(&self) -> bool {
        self.shared.cancel.load(Ordering::SeqCst)
    }
}

struct QuietReporter;
impl Reporter for QuietReporter {}

fn platform() -> UiResult<Platform> {
    Platform::current().ok_or_else(|| UiError::other("Unsupported operating system."))
}

fn dirs() -> UiResult<AppDirs> {
    Ok(AppDirs::default_location()?)
}

async fn blocking<T, F>(work: F) -> UiResult<T>
where
    T: Send + 'static,
    F: FnOnce() -> UiResult<T> + Send + 'static,
{
    tauri::async_runtime::spawn_blocking(work)
        .await
        .map_err(|error| UiError::other(format!("The task stopped unexpectedly: {error}")))?
}

struct Busy(Arc<Shared>);

impl Busy {
    fn claim(shared: &Arc<Shared>) -> UiResult<Self> {
        if shared.busy.swap(true, Ordering::SeqCst) {
            return Err(UiError::other(
                "Another task is still running. Wait for it to finish.",
            ));
        }
        shared.cancel.store(false, Ordering::SeqCst);
        Ok(Self(shared.clone()))
    }
}

impl Drop for Busy {
    fn drop(&mut self) {
        self.0.busy.store(false, Ordering::SeqCst);
    }
}

fn resolve_payload(app: &AppHandle) -> Option<PathBuf> {
    if let Ok(resource_dir) = app.path().resource_dir() {
        let candidate = resource_dir.join("payload");
        if candidate.join("manifest.json").is_file() {
            return Some(candidate);
        }
    }
    guard::resolve_payload_dir(None)
}

#[tauri::command]
async fn snapshot(app: AppHandle) -> UiResult<Snapshot> {
    blocking(move || {
        let dirs = dirs()?;
        dirs.ensure()?;
        let mut state = State::load(&dirs);
        let ctx = Context::new(dirs, platform()?, APP_VERSION, &QuietReporter);
        let payload = resolve_payload(&app);
        Ok(status::snapshot_with_payload(
            &ctx,
            &mut state,
            payload.as_deref(),
        ))
    })
    .await
}

#[tauri::command]
async fn list_profiles(app: AppHandle) -> UiResult<Vec<ClubProfile>> {
    blocking(move || {
        let payload = resolve_payload(&app).ok_or_else(|| {
            UiError::other("Bundled payload directory was not found.")
        })?;
        Ok(profiles::load_profiles(&payload)?)
    })
    .await
}

#[tauri::command]
async fn install(
    app: AppHandle,
    shared: tauri::State<'_, Arc<Shared>>,
    profile_slug: Option<String>,
    install_gta_skin: bool,
    create_shortcut: bool,
    skin_only: bool,
) -> UiResult<FullInstallReport> {
    let shared = shared.inner().clone();
    blocking(move || {
        let _busy = Busy::claim(&shared)?;
        let dirs = dirs()?;
        let payload = resolve_payload(&app).ok_or_else(|| {
            UiError::other("Bundled payload directory was not found.")
        })?;
        let reporter = WindowReporter {
            app,
            shared: shared.clone(),
        };
        let ctx = Context::new(dirs, platform()?, APP_VERSION, &reporter);
        let exe = std::env::current_exe().ok();
        let report = installer::install_full(
            &ctx,
            &payload,
            InstallOptions {
                profile_slug,
                install_gta_skin,
                create_shortcut,
                skin_only,
                shortcut_target_exe: exe,
            },
        )?;
        Ok(report)
    })
    .await
}

#[tauri::command]
async fn apply_profile(
    app: AppHandle,
    shared: tauri::State<'_, Arc<Shared>>,
    slug: String,
) -> UiResult<ClubProfile> {
    let shared = shared.inner().clone();
    blocking(move || {
        let _busy = Busy::claim(&shared)?;
        let dirs = dirs()?;
        let payload = resolve_payload(&app).ok_or_else(|| {
            UiError::other("Bundled payload directory was not found.")
        })?;
        let list = profiles::load_profiles(&payload)?;
        let reporter = WindowReporter {
            app,
            shared: shared.clone(),
        };
        let ctx = Context::new(dirs, platform()?, APP_VERSION, &reporter);
        let mut state = State::load(&ctx.dirs);
        let (game, _, _) = status::resolve_folders(&ctx, &mut state);
        let user_dir = state.user_dir.clone().ok_or(Error::NoUserDir)?;
        Ok(profiles::apply_profile_only(
            &ctx,
            &user_dir,
            game.as_ref().map(|g| g.root.as_path()),
            Some(&payload),
            &list,
            &slug,
            &mut state,
        )?)
    })
    .await
}

#[tauri::command]
async fn take_snapshot(
    app: AppHandle,
    shared: tauri::State<'_, Arc<Shared>>,
    force: bool,
) -> UiResult<usize> {
    let shared = shared.inner().clone();
    blocking(move || {
        let _busy = Busy::claim(&shared)?;
        let dirs = dirs()?;
        let reporter = WindowReporter {
            app,
            shared: shared.clone(),
        };
        let ctx = Context::new(dirs, platform()?, APP_VERSION, &reporter);
        let mut state = State::load(&ctx.dirs);
        let (game, _, _) = status::resolve_folders(&ctx, &mut state);
        let game = game.ok_or(Error::NoGame)?;
        Ok(ui_patch::take_manual_snapshot(&ctx, &game, force)?)
    })
    .await
}

#[tauri::command]
async fn restore_bundles(
    app: AppHandle,
    shared: tauri::State<'_, Arc<Shared>>,
) -> UiResult<RestoreReport> {
    let shared = shared.inner().clone();
    blocking(move || {
        let _busy = Busy::claim(&shared)?;
        let dirs = dirs()?;
        let reporter = WindowReporter {
            app,
            shared: shared.clone(),
        };
        let ctx = Context::new(dirs, platform()?, APP_VERSION, &reporter);
        let mut state = State::load(&ctx.dirs);
        let (game, _, _) = status::resolve_folders(&ctx, &mut state);
        let game = game.ok_or(Error::NoGame)?;
        Ok(restore::restore_bundles(&ctx, &game, &mut state)?)
    })
    .await
}

#[tauri::command]
async fn uninstall(
    app: AppHandle,
    shared: tauri::State<'_, Arc<Shared>>,
    remove_gta_skin: bool,
) -> UiResult<UninstallReport> {
    let shared = shared.inner().clone();
    blocking(move || {
        let _busy = Busy::claim(&shared)?;
        let dirs = dirs()?;
        let reporter = WindowReporter {
            app,
            shared: shared.clone(),
        };
        let ctx = Context::new(dirs, platform()?, APP_VERSION, &reporter);
        Ok(installer::uninstall_full(&ctx, remove_gta_skin)?)
    })
    .await
}

#[tauri::command]
async fn set_game_dir(path: PathBuf) -> UiResult<()> {
    blocking(move || {
        let ctx = Context::new(dirs()?, platform()?, APP_VERSION, &QuietReporter);
        status::set_game_dir(&ctx, &path)?;
        Ok(())
    })
    .await
}

#[tauri::command]
async fn set_user_dir(path: PathBuf) -> UiResult<()> {
    blocking(move || {
        let ctx = Context::new(dirs()?, platform()?, APP_VERSION, &QuietReporter);
        status::set_user_dir(&ctx, &path)?;
        Ok(())
    })
    .await
}

#[tauri::command]
async fn inspect_stadiums(path: Option<PathBuf>) -> UiResult<StadiumPackStatus> {
    blocking(move || {
        let dirs = dirs()?;
        let state = State::load(&dirs);
        let plat = platform()?;
        let user_dir = state.user_dir.clone().or_else(|| {
            discover::find_user_dirs(plat, None).into_iter().next()
        });
        Ok(stadiums_check::inspect_stadium_pack(
            plat,
            user_dir.as_deref(),
            path.as_deref(),
        ))
    })
    .await
}

#[tauri::command]
async fn create_shortcut() -> UiResult<PathBuf> {
    blocking(move || {
        let plat = platform()?;
        let exe = std::env::current_exe()
            .map_err(|e| UiError::other(format!("Could not locate executable: {e}")))?;
        Ok(shortcut::create_shortcut(plat, &exe)?)
    })
    .await
}

#[tauri::command]
fn open_folder(app: AppHandle, which: String) -> UiResult<()> {
    let dirs = dirs()?;
    let state = State::load(&dirs);
    let path = match which.as_str() {
        "logs" => Some(dirs.logs()),
        "backups" => Some(dirs.backups()),
        "game" => state.game_dir,
        "user" => state.user_dir,
        "skin" => state
            .user_dir
            .map(|dir| dir.join("skins").join(fea_core::SKIN_FOLDER)),
        "stadiums" => state
            .user_dir
            .map(|dir| dir.join("graphics").join("FEA-Stadiums")),
        _ => None,
    };
    let path = path.ok_or_else(|| UiError::other("That folder does not exist yet."))?;
    let _ = std::fs::create_dir_all(&path);
    app.opener()
        .open_path(path.to_string_lossy(), None::<&str>)
        .map_err(|error| UiError::other(format!("Could not open {}: {error}", path.display())))
}

fn is_allowed_external_url(raw: &str) -> bool {
    let Ok(parsed) = url::Url::parse(raw) else {
        return false;
    };
    if parsed.scheme() != "https" || !parsed.username().is_empty() || parsed.password().is_some() {
        return false;
    }
    match parsed.host_str() {
        Some("x.com") => parsed.path() == "/femrealbayrak",
        Some("github.com") => {
            parsed.path() == "/Holymanrepo/fea-skin-27"
                || parsed.path().starts_with("/Holymanrepo/fea-skin-27/releases")
        }
        Some("help.steampowered.com") => true,
        _ => false,
    }
}

#[tauri::command]
fn open_link(app: AppHandle, url: String) -> UiResult<()> {
    if !is_allowed_external_url(&url) {
        return Err(UiError::other("That external link is not allowed."));
    }
    app.opener()
        .open_url(url, None::<&str>)
        .map_err(|error| UiError::other(format!("Could not open link: {error}")))
}

#[tauri::command]
fn cancel(shared: tauri::State<'_, Arc<Shared>>) {
    shared.cancel.store(true, Ordering::SeqCst);
}

/// Single GitHub Releases API request (10 second timeout) comparing the
/// latest release tag with the version this build was compiled with.
#[tauri::command]
async fn check_latest_release() -> UiResult<ReleaseCheck> {
    blocking(move || {
        let plat = platform()?;
        Ok(update::check_latest_release(APP_VERSION, plat))
    })
    .await
}

/// Downloads one release archive into the app's `downloads` folder and
/// verifies it against SHA256SUMS.txt. Only runs when the user clicks
/// Download; nothing is extracted or installed.
#[tauri::command]
async fn download_release_asset(
    app: AppHandle,
    asset_name: String,
    download_url: String,
    sha256sums_url: String,
) -> UiResult<DownloadResult> {
    blocking(move || {
        let dirs = dirs()?;
        dirs.ensure()?;
        let mut on_progress = |progress: &DownloadProgress| {
            let _ = app.emit("update://download-progress", progress.clone());
        };
        Ok(update::download_release_asset(
            &dirs,
            &asset_name,
            &download_url,
            &sha256sums_url,
            &mut on_progress,
        )?)
    })
    .await
}


#[tauri::command]
async fn download_stadium_pack(
    app: AppHandle,
    shared: tauri::State<'_, Arc<Shared>>,
) -> UiResult<StadiumPackStatus> {
    let shared = shared.inner().clone();
    blocking(move || {
        let _busy = Busy::claim(&shared)?;
        let dirs = dirs()?;
        dirs.ensure()?;
        let state = State::load(&dirs);
        let plat = platform()?;
        let user_dir = state.user_dir.clone();
        let reporter_app = app.clone();
        let mut on_progress = |progress: &update::DownloadProgress| {
            let _ = reporter_app.emit("update://download-progress", progress.clone());
        };
        Ok(stadium_download::download_and_extract_stadium_pack(
            &dirs,
            plat,
            user_dir.as_deref(),
            &mut on_progress,
        )?)
    })
    .await
}



#[tauri::command]
async fn apply_downloaded_update(app: AppHandle, path: String) -> UiResult<()> {
    let staged = std::path::PathBuf::from(path);
    #[cfg(not(windows))]
    let app_for_open = app.clone();

    #[cfg(windows)]
    {
        use fea_core::update::{extract_windows_exe_from_zip, validate_windows_executable};

        if !staged.is_file() {
            return Err(UiError::other("The staged update file does not exist."));
        }

        // Resolve the actual runnable .exe: extract from a .zip, validate a
        // bare .exe, or hand off to a -setup.exe installer.
        let staged_exe = if staged
            .extension()
            .and_then(|e| e.to_str())
            .map(|e| e.eq_ignore_ascii_case("zip"))
            .unwrap_or(false)
        {
            extract_windows_exe_from_zip(&staged)
                .map_err(|e| UiError::other(format!("Could not extract update: {e}")))?
        } else {
            validate_windows_executable(&staged).map_err(|e| {
                UiError::other(format!("Downloaded update is not a valid executable: {e}"))
            })?;
            staged.clone()
        };

        let is_installer = staged_exe
            .file_name()
            .and_then(|n| n.to_str())
            .map(|n| n.to_ascii_lowercase().contains("setup"))
            .unwrap_or(false);

        if is_installer {
            std::process::Command::new(&staged_exe)
                .spawn()
                .map_err(|e| UiError::other(format!("Could not start installer: {e}")))?;
            app.exit(0);
            return Ok(());
        }

        validate_windows_executable(&staged_exe).map_err(|e| {
            UiError::other(format!("Downloaded update failed validation: {e}"))
        })?;

        let current = std::env::current_exe()
            .map_err(|e| UiError::other(format!("Could not locate executable: {e}")))?;
        let script = std::env::temp_dir().join("fea-companion-update.ps1");
        let parent_pid = std::process::id();
        let staged_str = staged_exe.display().to_string().replace("'", "''");
        let current_str = current.display().to_string().replace("'", "''");
                      let script_text = format!(
                "$log = Join-Path $env:TEMP 'fea-companion-update.log'\n\
                 function Write-Log($msg) {{ Add-Content -LiteralPath $log -Value ('{{0:yyyy-MM-dd HH:mm:ss}} {{1}}' -f (Get-Date), $msg) }}\n\
                 Write-Log '=== update start ==='\n\
                 Write-Log 'destination={current}'\n\
                 Write-Log 'staged={staged}'\n\
                 $parent = {parent}\n\
                 while (Get-Process -Id $parent -ErrorAction SilentlyContinue) {{ Start-Sleep -Milliseconds 500 }}\n\
                 Write-Log 'parent process exited'\n\
                 $backup = '{current}.bak'\n\
                 if (Test-Path -LiteralPath '{current}') {{\n\
                     $pre = (Get-FileHash -LiteralPath '{current}' -Algorithm SHA256).Hash\n\
                     Write-Log ('pre-sha256=' + $pre)\n\
                     Copy-Item -LiteralPath '{current}' -Destination $backup -Force\n\
                 }}\n\
                 try {{\n\
                     Copy-Item -LiteralPath '{staged}' -Destination '{current}' -Force\n\
                     if (-not (Test-Path -LiteralPath '{current}')) {{ throw 'replace failed' }}\n\
                     $bytes = [System.IO.File]::ReadAllBytes('{current}')\n\
                     if ($bytes.Length -eq 0 -or $bytes[0] -ne 0x4D -or $bytes[1] -ne 0x5A) {{ throw 'invalid PE header after replace' }}\n\
                     $post = (Get-FileHash -LiteralPath '{current}' -Algorithm SHA256).Hash\n\
                     Write-Log ('post-sha256=' + $post)\n\
                     Write-Log ('size=' + $bytes.Length)\n\
                     Write-Log 'MZ header check: PASS'\n\
                     if (Test-Path -LiteralPath $backup) {{ Remove-Item -LiteralPath $backup -Force }}\n\
                     Write-Log 'update succeeded'\n\
                     Start-Process -FilePath '{current}'\n\
                 }} catch {{\n\
                     Write-Log ('update failed: ' + $_.Exception.Message)\n\
                     if (Test-Path -LiteralPath $backup) {{\n\
                         Write-Log 'rollback triggered'\n\
                         Copy-Item -LiteralPath $backup -Destination '{current}' -Force\n\
                         if (Test-Path -LiteralPath '{current}') {{\n\
                             $rb = (Get-FileHash -LiteralPath '{current}' -Algorithm SHA256).Hash\n\
                             Write-Log ('rollback-sha256=' + $rb)\n\
                         }}\n\
                     }}\n\
                     throw\n\
                 }}\n",
                parent = parent_pid,
                staged = staged_str,
                current = current_str,
            );
        std::fs::write(&script, script_text)
            .map_err(|e| UiError::other(format!("Could not write updater script: {e}")))?;
        std::process::Command::new("powershell")
            .args(["-NoProfile", "-ExecutionPolicy", "Bypass", "-WindowStyle", "Hidden", "-File"])
            .arg(&script)
            .spawn()
            .map_err(|e| UiError::other(format!("Could not start updater: {e}")))?;

        // Exit after handing off so the sidecar can replace this executable.
        app.exit(0);
        return Ok(());
    }

    #[cfg(not(windows))]
    {
        if !staged.is_file() {
            return Err(UiError::other("The staged update file does not exist."));
        }
        // Platform-safe fallback: open the staged file for the user/OS to apply.
        let _ = app_for_open.opener().open_path(staged.to_string_lossy(), None::<&str>);
    }

    Ok(())
}


fn main() {
    tauri::Builder::default()
        .plugin(tauri_plugin_dialog::init())
        .plugin(tauri_plugin_opener::init())
        .manage(Arc::new(Shared::default()))
        .invoke_handler(tauri::generate_handler![
            snapshot,
            list_profiles,
            install,
            apply_profile,
            take_snapshot,
            restore_bundles,
            uninstall,
            set_game_dir,
            set_user_dir,
            inspect_stadiums,
            download_stadium_pack,
            create_shortcut,
            open_folder,
            open_link,
            cancel,
            check_latest_release,
            download_release_asset,
            apply_downloaded_update,
        ])
        .run(tauri::generate_context!())
        .expect("error while running FEA-27 Companion");
}
