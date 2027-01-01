//! Full atomic installer and uninstaller for FEA-27 Companion.
//!
//! Enforces:
//! - FM27 closed gate
//! - Writability probe on both `bundle_dir` and `skins_dir`
//! - `hollyman-27` side-by-side conflict detection
//! - Full `manifest.json` SHA-256 verification + `stadium-city.uss` guard check (pre/staged/post)
//! - Mandatory 35-VTA bundle delta patching with pre-write vanilla snapshot & atomic rollback
//! - Optional GTA Skin + Desktop shortcut/launcher creation

use std::collections::HashMap;
use std::fs;
use std::path::{Path, PathBuf};

use serde::Serialize;

use crate::discover::GameInstall;
use crate::error::{Error, IoContext, Result};
use crate::guard::{self, PayloadManifest};
use crate::journal::Journal;
use crate::plan;
use crate::process;
use crate::profiles::{self, ClubProfile};
use crate::report::{Context, Step};
use crate::restore;
use crate::shortcut;
use crate::state::State;
use crate::status;
use crate::ui_patch;
use crate::util;

#[derive(Clone, Debug, Default)]
pub struct InstallOptions {
    pub profile_slug: Option<String>,
    pub install_gta_skin: bool,
    pub create_shortcut: bool,
    pub skin_only: bool,
    pub shortcut_target_exe: Option<PathBuf>,
}

#[derive(Clone, Debug, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct FullInstallReport {
    pub version: String,
    pub skin_dir: PathBuf,
    pub active_profile_slug: Option<String>,
    pub patched_bundles: Vec<String>,
    pub bundle_patch_skipped_reason: Option<String>,
    pub gta_installed: bool,
    pub hollyman_installed: bool,
    pub conflict_note: String,
    pub shortcut_path: Option<PathBuf>,
    pub guard_match: bool,
}

#[derive(Clone, Debug, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct UninstallReport {
    pub restored_bundles: Vec<String>,
    pub missing_backup: Vec<String>,
    pub skin_removed: bool,
    pub gta_removed: bool,
}

pub fn conflict_note(hollyman_installed: bool) -> String {
    if hollyman_installed {
        "UYARI: hollyman-27 klasoru mevcut. Bundle duzeyinde son yazan kazanir; FEA ve Hollyman ayni bundle'i patch'liyorsa cakisma riski var.".to_string()
    } else {
        "hollyman-27 bulunamadi; yan yana kurulum cakismasi yok.".to_string()
    }
}

pub fn install_full(
    ctx: &Context<'_>,
    payload_dir: &Path,
    opts: InstallOptions,
) -> Result<FullInstallReport> {
    ctx.dirs.ensure()?;
    ctx.progress(Step::Checking, "Checking FM27 process and paths", 5.0, true);

    let mut state = State::load(&ctx.dirs);
    let (game, _, _) = status::resolve_folders(ctx, &mut state);
    let user_dir = state.user_dir.clone().ok_or(Error::NoUserDir)?;

    let running = game
        .as_ref()
        .map(|g| process::game_running(&g.root))
        .unwrap_or_else(process::any_game_running);
    if running {
        return Err(Error::GameRunning);
    }

    let game_ref: Option<&GameInstall> = if opts.skin_only {
        game.as_ref()
    } else {
        Some(game.as_ref().ok_or(Error::NoGame)?)
    };

    let skins_dir = user_dir.join("skins");
    fs::create_dir_all(&skins_dir)
        .ctx(|| format!("Could not create {}", skins_dir.display()))?;
    if !util::probe_writable(&skins_dir) {
        return Err(Error::NotWritable {
            path: skins_dir,
            hint: "Check Documents folder permissions.".into(),
        });
    }
    if let Some(g) = game_ref {
        if !util::probe_writable(&g.bundle_dir) {
            return Err(Error::NotWritable {
                path: g.bundle_dir.clone(),
                hint: "Close FM27 or run as Administrator.".into(),
            });
        }
    }

    let hollyman_installed = skins_dir.join("hollyman-27").is_dir();
    let conflict = conflict_note(hollyman_installed);
    ctx.log(format!("Side-by-side check: {conflict}"));

    // Gate 4: Full payload manifest SHA-256 + stadium-city.uss guard
    ctx.progress(Step::Checking, "Verifying payload manifest & guard", 18.0, true);
    let manifest: PayloadManifest = guard::verify_payload_full(payload_dir)?;
    ctx.log(format!(
        "Payload verified: {} files, version={}, guard=MATCH",
        manifest.files.len(),
        manifest.version
    ));

    // Optional club profile render
    let profiles = profiles::load_profiles(payload_dir).unwrap_or_default();
    let selected_profile: Option<ClubProfile> = if let Some(ref slug) = opts.profile_slug {
        Some(
            profiles::find_profile(&profiles, slug)
                .ok_or_else(|| Error::other(format!("Club profile not found: {slug}")))?
                .clone(),
        )
    } else if let Some(ref active) = state.active_variant {
        profiles::find_profile(&profiles, active).cloned()
    } else {
        None
    };

    let rendered = selected_profile
        .as_ref()
        .map(profiles::render_profile)
        .transpose()?;

    let mut hash_overrides: HashMap<String, String> = HashMap::new();
    if let Some(ref r) = rendered {
        hash_overrides.insert("skin/fea-27/fea-theme.uss".to_string(), r.theme_sha256.clone());
        hash_overrides.insert(
            "skin/fea-27/fea-backdrop.uss".to_string(),
            r.backdrop_sha256.clone(),
        );
    }

    let fea_src = payload_dir.join("skin").join(crate::SKIN_FOLDER);
    if !fea_src.is_dir() {
        return Err(Error::Manifest("Missing payload/skin/fea-27 directory.".into()));
    }
    let gta_src = payload_dir.join("gta-skin");
    let gta_selected = gta_src.is_dir();

    let fea_target = plan::skin_dir(&user_dir);
    let fea_new = skins_dir.join("fea-27.fea-new");
    let fea_old = skins_dir.join("fea-27.fea-old");
    let graphics_dir = user_dir.join("graphics");
    let gta_target = graphics_dir.join("gta-skin");
    let gta_new = graphics_dir.join("gta-skin.fea-new");
    let gta_old = graphics_dir.join("gta-skin.fea-old");

    if ctx.cancelled() {
        return Err(Error::Cancelled);
    }

    // Stage skin & GTA files into .fea-new
    ctx.progress(Step::Staging, "Staging FEA-27 skin files", 30.0, true);
    let _ = util::remove_dir_retry(&fea_new);
    let _ = util::remove_dir_retry(&fea_old);
    copy_dir_all(&fea_src, &fea_new)?;

    if let Some(ref r) = rendered {
        util::write_atomic(&fea_new.join("fea-theme.uss"), &r.theme_bytes)?;
        util::write_atomic(&fea_new.join("fea-backdrop.uss"), &r.backdrop_bytes)?;
    }

    if !guard::verify_guard_file(&fea_new.join(guard::GUARD_REL_SKIN)) {
        let _ = util::remove_dir_retry(&fea_new);
        return Err(Error::other("Staged stadium-city.uss guard mismatch!"));
    }
    guard::verify_subtree(&fea_new, &manifest, "skin/fea-27", Some(&hash_overrides))?;

    if gta_selected {
        fs::create_dir_all(&graphics_dir)
            .ctx(|| format!("Could not create {}", graphics_dir.display()))?;
        let _ = util::remove_dir_retry(&gta_new);
        let _ = util::remove_dir_retry(&gta_old);
        copy_dir_all(&gta_src, &gta_new)?;
        guard::verify_subtree(&gta_new, &manifest, "gta-skin", None)?;
    }

    if ctx.cancelled() {
        let _ = util::remove_dir_retry(&fea_new);
        if gta_selected {
            let _ = util::remove_dir_retry(&gta_new);
        }
        return Err(Error::Cancelled);
    }

    // Mandatory 35-VTA bundle delta patch (with pre-write snapshot + rollback)
    let mut patched_bundles = Vec::new();
    let mut bundle_patch_skipped_reason = None;
    let delta_path = fea_new.join(crate::UI_PATCH_REL_PATH);

    if !opts.skin_only {
        if let Some(g) = game_ref {
            if delta_path.is_file() {
                let patch_res = ui_patch::patch_bundles_transactional(
                    ctx,
                    g,
                    &delta_path,
                    &mut state,
                    true,
                );
                match patch_res {
                    Ok(outcome) => {
                        patched_bundles = outcome.patched_bundles;
                        bundle_patch_skipped_reason = outcome.skipped_reason;
                    }
                    Err(err) => {
                        let _ = util::remove_dir_retry(&fea_new);
                        if gta_selected {
                            let _ = util::remove_dir_retry(&gta_new);
                        }
                        return Err(err);
                    }
                }
            }
        }
    }

    // Atomic skin + GTA swap with full rollback (including bundle restore!) on failure
    ctx.progress(Step::Swapping, "Swapping FEA-27 skin into place", 85.0, false);
    let mut fea_swapped = false;
    let mut gta_swapped = false;

    let swap_res: Result<()> = (|| {
        if fea_target.exists() {
            util::rename_retry(&fea_target, &fea_old)?;
        }
        util::rename_retry(&fea_new, &fea_target)?;
        fea_swapped = true;

        if !guard::verify_guard_file(&fea_target.join(guard::GUARD_REL_SKIN)) {
            return Err(Error::other("Post-swap stadium-city.uss guard violation!"));
        }
        guard::verify_subtree(&fea_target, &manifest, "skin/fea-27", Some(&hash_overrides))?;

        if gta_selected {
            if gta_target.exists() {
                util::rename_retry(&gta_target, &gta_old)?;
            }
            util::rename_retry(&gta_new, &gta_target)?;
            gta_swapped = true;
            guard::verify_subtree(&gta_target, &manifest, "gta-skin", None)?;
        }
        Ok(())
    })();

    if let Err(err) = swap_res {
        ctx.log(format!("Atomic rollback triggered: {err}"));
        if fea_swapped || fea_old.exists() {
            let _ = util::remove_dir_retry(&fea_target);
            if fea_old.exists() {
                let _ = util::rename_retry(&fea_old, &fea_target);
            }
        }
        let _ = util::remove_dir_retry(&fea_new);

        if gta_selected {
            if gta_swapped || gta_old.exists() {
                let _ = util::remove_dir_retry(&gta_target);
                if gta_old.exists() {
                    let _ = util::rename_retry(&gta_old, &gta_target);
                }
            }
            let _ = util::remove_dir_retry(&gta_new);
        }

        if let Some(g) = game_ref {
            let _ = restore::restore_bundles(ctx, g, &mut state);
        }
        return Err(err);
    }

    let _ = util::remove_dir_retry(&fea_old);
    if gta_selected {
        let _ = util::remove_dir_retry(&gta_old);
    }

    let active_slug = selected_profile
        .as_ref()
        .map(|p| p.slug.clone())
        .or_else(|| profiles::detect_active_slug(&fea_target));

    let mut shortcut_path = None;
    if opts.create_shortcut {
        let target = opts
            .shortcut_target_exe
            .or_else(|| std::env::current_exe().ok());
        if let Some(exe) = target {
            match shortcut::create_shortcut(ctx.platform, &exe) {
                Ok(p) => {
                    ctx.log(format!("Created shortcut: {}", p.display()));
                    shortcut_path = Some(p);
                }
                Err(e) => {
                    ctx.log(format!("Shortcut warning: {e}"));
                }
            }
        }
    }

    state.active_variant = active_slug.clone();
    state.save(&ctx.dirs)?;
    let mut journal = Journal::load(&ctx.dirs);
    journal.clear();
    let _ = journal.save(&ctx.dirs);

    ctx.progress(Step::Finishing, "Install complete", 100.0, false);
    ctx.log(format!(
        "Install complete: version={}, profile={}, bundles={}, guard=MATCH",
        manifest.version,
        active_slug.as_deref().unwrap_or("default"),
        patched_bundles.len()
    ));

    Ok(FullInstallReport {
        version: manifest.version,
        skin_dir: fea_target,
        active_profile_slug: active_slug,
        patched_bundles,
        bundle_patch_skipped_reason,
        gta_installed: gta_selected,
        hollyman_installed,
        conflict_note: conflict,
        shortcut_path,
        guard_match: true,
    })
}

pub fn uninstall_full(ctx: &Context<'_>, remove_gta_skin: bool) -> Result<UninstallReport> {
    ctx.dirs.ensure()?;
    let mut state = State::load(&ctx.dirs);
    let (game, _, _) = status::resolve_folders(ctx, &mut state);

    let running = game
        .as_ref()
        .map(|g| process::game_running(&g.root))
        .unwrap_or_else(process::any_game_running);
    if running {
        return Err(Error::GameRunning);
    }

    let mut restored_bundles = Vec::new();
    let mut missing_backup = Vec::new();
    if let Some(g) = game.as_ref() {
        let report = restore::restore_bundles(ctx, g, &mut state)?;
        restored_bundles = report.restored;
        missing_backup = report.missing_backup;
    }

    let mut skin_removed = false;
    let mut gta_removed = false;
    if let Some(user_dir) = state.user_dir.as_deref() {
        let skin_dir = plan::skin_dir(user_dir);
        if skin_dir.is_dir() && !plan::is_dev_copy(&skin_dir) {
            util::remove_dir_retry(&skin_dir)?;
            skin_removed = true;
        }
        if remove_gta_skin {
            let gta_dir = user_dir.join("graphics").join("gta-skin");
            if gta_dir.is_dir() {
                util::remove_dir_retry(&gta_dir)?;
                gta_removed = true;
            }
        }
    }

    state.active_variant = None;
    state.save(&ctx.dirs)?;
    ctx.log(format!(
        "Uninstall complete: restored={}, skin_removed={skin_removed}, gta_removed={gta_removed}",
        restored_bundles.len()
    ));

    Ok(UninstallReport {
        restored_bundles,
        missing_backup,
        skin_removed,
        gta_removed,
    })
}

fn copy_dir_all(src: &Path, dst: &Path) -> Result<()> {
    fs::create_dir_all(dst).ctx(|| format!("Could not create {}", dst.display()))?;
    for entry in fs::read_dir(src).ctx(|| format!("Could not read {}", src.display()))? {
        let entry = entry.ctx(|| format!("Could not inspect {}", src.display()))?;
        let path = entry.path();
        let target = dst.join(entry.file_name());
        if path.is_dir() {
            copy_dir_all(&path, &target)?;
        } else {
            fs::copy(&path, &target).ctx(|| {
                format!("Could not copy {} to {}", path.display(), target.display())
            })?;
        }
    }
    Ok(())
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::report::Silent;
    use crate::slots;
    use crate::Platform;

    #[test]
    fn install_full_rolls_back_skin_when_bundle_delta_fails() {
        let tmp = tempfile::tempdir().unwrap();
        let home = tmp.path().join("home");
        let game_root = tmp.path().join("FM27");
        let user_dir = tmp.path().join("UserFM27");
        let payload = tmp.path().join("payload");

        let bundle_dir = Platform::current().unwrap().bundle_dir(&game_root);
        fs::create_dir_all(&bundle_dir).unwrap();
        // Put invalid dummy bundle bytes so VTA delta fails
        fs::write(bundle_dir.join(slots::GAMEWORLD_BUNDLE), b"not-unityfs").unwrap();

        let existing_skin = user_dir.join("skins").join("fea-27");
        fs::create_dir_all(&existing_skin).unwrap();
        fs::write(existing_skin.join("marker.txt"), b"original-skin").unwrap();

        let skin_payload = payload.join("skin").join("fea-27");
        fs::create_dir_all(skin_payload.join("modules")).unwrap();
        fs::create_dir_all(skin_payload.join("patches")).unwrap();

        // Use real stadium-city.uss bytes if repo file exists, else skip
        let repo_guard = Path::new(env!("CARGO_MANIFEST_DIR"))
            .join("../../../src/styles/modules/stadium-city.uss");
        if !repo_guard.is_file() {
            return;
        }
        let guard_bytes = fs::read(&repo_guard).unwrap();
        let guard_sha = util::sha256_bytes(&guard_bytes);
        assert_eq!(guard_sha, guard::GUARD_EXPECTED_SHA256);
        fs::write(skin_payload.join("modules/stadium-city.uss"), &guard_bytes).unwrap();
        fs::write(skin_payload.join("skin.json"), b"{}").unwrap();

        let delta_json = serde_json::json!({
            "schema": 3,
            "bundles": [{
                "bundle": slots::GAMEWORLD_BUNDLE,
                "patches": [{
                    "assetName": "Dummy",
                    "pathId": 123,
                    "originalSha256": "0000000000000000000000000000000000000000000000000000000000000000",
                    "patchedSha256": "1111111111111111111111111111111111111111111111111111111111111111",
                    "ops": []
                }]
            }]
        });
        fs::write(
            skin_payload.join("patches/fea-ui-patch.json"),
            serde_json::to_vec(&delta_json).unwrap(),
        )
        .unwrap();

        let manifest_files = vec![
            serde_json::json!({
                "path": "skin/fea-27/modules/stadium-city.uss",
                "size": guard_bytes.len(),
                "sha256": guard_sha
            }),
            serde_json::json!({
                "path": "skin/fea-27/skin.json",
                "size": 2,
                "sha256": util::sha256_bytes(b"{}")
            }),
            serde_json::json!({
                "path": "skin/fea-27/patches/fea-ui-patch.json",
                "size": fs::metadata(skin_payload.join("patches/fea-ui-patch.json")).unwrap().len(),
                "sha256": util::sha256_file(&skin_payload.join("patches/fea-ui-patch.json"), |_| {}).unwrap()
            }),
        ];
        let manifest = serde_json::json!({
            "schema": 1,
            "version": "0.3.0",
            "contact": guard::CONTACT,
            "guard": { "path": guard::GUARD_REL_PAYLOAD, "sha256": guard::GUARD_EXPECTED_SHA256 },
            "files": manifest_files
        });
        fs::write(
            payload.join("manifest.json"),
            serde_json::to_vec_pretty(&manifest).unwrap(),
        )
        .unwrap();

        let dirs = crate::paths::AppDirs::at(&home);
        dirs.ensure().unwrap();
        let mut state = State::default();
        state.game_dir = Some(game_root);
        state.user_dir = Some(user_dir);
        state.save(&dirs).unwrap();

        let ctx = Context::new(dirs, Platform::current().unwrap(), "0.3.0", &Silent);
        let res = install_full(&ctx, &payload, InstallOptions::default());
        assert!(res.is_err(), "install_full must fail when bundle delta fails");
        assert!(
            existing_skin.join("marker.txt").is_file(),
            "existing skin must remain intact after failed bundle patch"
        );
    }
}
