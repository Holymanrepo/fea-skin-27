//! Where the game and user folders are, and what state the bundles are in.

use std::path::{Path, PathBuf};

use serde::Serialize;

use crate::discover::{self, GameInstall};
use crate::error::Result;
use crate::guard;
use crate::installer;
use crate::plan;
use crate::process;
use crate::profiles;
use crate::report::Context;
use crate::shortcut;
use crate::slots::{self, BundleSlot};
use crate::stadiums_check::{self, StadiumPackStatus};
use crate::state::State;
use crate::util;
use crate::Platform;

#[derive(Clone, Debug, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct BundleState {
    pub bundle: String,
    pub slot: BundleSlot,
    pub exists: bool,
    pub on_disk_sha256: Option<String>,
    /// The file on disk is the patched file this engine wrote.
    pub patched: bool,
    /// The clean original is in the backup folder.
    pub backup_available: bool,
}

#[derive(Clone, Debug, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct Snapshot {
    pub app_version: String,
    pub platform: Platform,
    pub state_dir: PathBuf,
    pub backup_dir: PathBuf,
    pub log_dir: PathBuf,
    pub game_running: bool,
    pub game: Option<GameInstall>,
    pub game_candidates: Vec<GameInstall>,
    pub game_dir: Option<PathBuf>,
    pub bundle_dir: Option<PathBuf>,
    pub user_dir: Option<PathBuf>,
    pub user_candidates: Vec<PathBuf>,
    pub bundle_dir_writable: bool,
    pub skins_dir_writable: bool,
    pub payload_found: bool,
    pub payload_dir: Option<PathBuf>,
    pub manifest_valid: bool,
    pub manifest_file_count: usize,
    pub payload_guard_match: bool,
    pub skin_installed: bool,
    pub live_guard_match: bool,
    pub active_profile_slug: Option<String>,
    pub profile_count: usize,
    pub gta_payload_available: bool,
    pub gta_installed: bool,
    pub hollyman_installed: bool,
    pub conflict_note: String,
    pub shortcut_exists: bool,
    pub bundles: Vec<BundleState>,
    pub all_required_bundles_patched: bool,
    pub can_restore: bool,
    pub stadium_pack: StadiumPackStatus,
}

/// Works out which game and user folders to use.
pub fn resolve_folders(
    ctx: &Context<'_>,
    state: &mut State,
) -> (Option<GameInstall>, Vec<GameInstall>, Vec<PathBuf>) {
    let candidates = discover::find_games(ctx.platform);
    let remembered = state
        .game_dir
        .as_deref()
        .and_then(|dir| discover::validate_game_dir(dir, ctx.platform));
    let game = match remembered {
        Some(game) => Some(game),
        None if candidates.len() == 1 => Some(candidates[0].clone()),
        None => None,
    };
    let mut changed = false;
    let game_dir = game.as_ref().map(|g| g.root.clone());
    if state.game_dir != game_dir {
        state.game_dir = game_dir;
        changed = true;
    }

    let user_candidates = discover::find_user_dirs(ctx.platform, game.as_ref());
    let user_dir = state
        .user_dir
        .clone()
        .filter(|dir| dir.is_dir())
        .or_else(|| user_candidates.first().cloned());
    if state.user_dir != user_dir {
        state.user_dir = user_dir;
        changed = true;
    }
    if changed {
        let _ = state.save(&ctx.dirs);
    }
    (game, candidates, user_candidates)
}

pub fn set_game_dir(ctx: &Context<'_>, path: &Path) -> Result<GameInstall> {
    let install = discover::validate_game_dir(path, ctx.platform).ok_or_else(|| {
        crate::Error::other(format!(
            "{} is not a Football Manager 27 folder.",
            path.display()
        ))
    })?;
    let mut state = State::load(&ctx.dirs);
    state.game_dir = Some(install.root.clone());
    state.save(&ctx.dirs)?;
    Ok(install)
}

pub fn set_user_dir(ctx: &Context<'_>, path: &Path) -> Result<()> {
    if !path.is_dir() {
        return Err(crate::Error::other(format!(
            "{} does not exist.",
            path.display()
        )));
    }
    let mut state = State::load(&ctx.dirs);
    state.user_dir = Some(path.to_path_buf());
    state.save(&ctx.dirs)?;
    Ok(())
}

fn backup_for<'a>(state: &'a State, bundle: &str) -> Option<&'a str> {
    if bundle == slots::GAMEWORLD_BUNDLE {
        state.ui_patch_backup.as_deref()
    } else {
        state.extra_bundle_backups.get(bundle).map(String::as_str)
    }
}

fn patched_for<'a>(state: &'a State, bundle: &str) -> Option<&'a str> {
    if bundle == slots::GAMEWORLD_BUNDLE {
        state.ui_patch_patched_sha.as_deref()
    } else {
        state.extra_bundle_patched_shas.get(bundle).map(String::as_str)
    }
}

pub fn snapshot_with_payload(
    ctx: &Context<'_>,
    state: &mut State,
    explicit_payload: Option<&Path>,
) -> Snapshot {
    let (game, game_candidates, user_candidates) = resolve_folders(ctx, state);
    let user_dir = state.user_dir.clone();

    let game_running = game
        .as_ref()
        .map(|g| process::game_running(&g.root))
        .unwrap_or_else(process::any_game_running);

    let bundle_dir_writable = game
        .as_ref()
        .is_some_and(|g| util::probe_writable(&g.bundle_dir));
    let skins_dir_writable = user_dir.as_deref().is_some_and(|ud| {
        let s = ud.join("skins");
        if s.is_dir() {
            util::probe_writable(&s)
        } else {
            util::probe_writable(ud)
        }
    });

    let payload_dir = guard::resolve_payload_dir(explicit_payload);
    let payload_found = payload_dir.is_some();

    let mut manifest_valid = false;
    let mut manifest_file_count = 0usize;
    let mut payload_guard_match = false;
    let mut profile_count = 0usize;
    let mut gta_payload_available = false;

    if let Some(ref pdir) = payload_dir {
        payload_guard_match = guard::verify_guard_file(&pdir.join("skin/fea-27/modules/stadium-city.uss"));
        if let Ok(m) = guard::load_manifest(pdir) {
            manifest_file_count = m.files.len();
            manifest_valid = payload_guard_match
                && m.guard.sha256.eq_ignore_ascii_case(guard::GUARD_EXPECTED_SHA256)
                && !m.files.is_empty();
        }
        if let Ok(profs) = profiles::load_profiles(pdir) {
            profile_count = profs.len();
        }
        gta_payload_available = pdir.join("gta-skin").is_dir();
    }

    let skin_dir = user_dir.as_deref().map(plan::skin_dir);
    let skin_installed = skin_dir
        .as_deref()
        .is_some_and(|dir| dir.join("skin.json").is_file());
    let live_guard_match = skin_dir
        .as_deref()
        .is_some_and(|dir| guard::verify_guard_file(&dir.join(guard::GUARD_REL_SKIN)));

    let active_profile_slug = skin_dir
        .as_deref()
        .and_then(profiles::detect_active_slug)
        .or_else(|| state.active_variant.clone());

    let gta_installed = user_dir
        .as_deref()
        .is_some_and(|ud| ud.join("graphics").join("gta-skin").is_dir());
    let hollyman_installed = user_dir
        .as_deref()
        .is_some_and(|ud| ud.join("skins").join("hollyman-27").is_dir());
    let conflict_note = installer::conflict_note(hollyman_installed);
    let shortcut_exists = shortcut::default_shortcut_path(ctx.platform).is_some_and(|p| p.exists());

    let mut bundles = Vec::new();
    if let Some(game) = &game {
        for slot in slots::ALL_SLOTS {
            let name = slot.bundle_name();
            let path = game.bundle_dir.join(name);
            let exists = path.is_file();
            let on_disk_sha256 = if exists {
                util::sha256_file(&path, |_| {}).ok()
            } else {
                None
            };
            let patched = match (on_disk_sha256.as_deref(), patched_for(state, name)) {
                (Some(on_disk), Some(patched)) => on_disk == patched,
                _ => false,
            };
            let orig_fallback = ctx.dirs.originals_dir().join(name).is_file();
            let backup_available = orig_fallback
                || backup_for(state, name)
                    .map(|sha| ctx.dirs.backup_file(ctx.platform, sha))
                    .is_some_and(|path| path.is_file());
            bundles.push(BundleState {
                bundle: name.to_string(),
                slot,
                exists,
                on_disk_sha256,
                patched,
                backup_available,
            });
        }
    }

    let required_slots = [BundleSlot::GameWorld, BundleSlot::Tiles, BundleSlot::Global];
    let all_required_bundles_patched = !bundles.is_empty()
        && required_slots.iter().all(|req| {
            bundles
                .iter()
                .find(|b| b.slot == *req)
                .is_some_and(|b| b.patched)
        });

    let can_restore = bundles
        .iter()
        .any(|bundle| (bundle.patched || bundle.slot == BundleSlot::GameWorld || bundle.slot == BundleSlot::Tiles || bundle.slot == BundleSlot::Global) && bundle.backup_available);

    let stadium_pack = stadiums_check::inspect_stadium_pack(ctx.platform, user_dir.as_deref(), None);

    Snapshot {
        app_version: ctx.app_version.clone(),
        platform: ctx.platform,
        state_dir: ctx.dirs.root().to_path_buf(),
        backup_dir: ctx.dirs.backups(),
        log_dir: ctx.dirs.logs(),
        game_running,
        game_dir: game.as_ref().map(|g| g.root.clone()),
        bundle_dir: game.as_ref().map(|g| g.bundle_dir.clone()),
        game,
        game_candidates,
        user_dir,
        user_candidates,
        bundle_dir_writable,
        skins_dir_writable,
        payload_found,
        payload_dir,
        manifest_valid,
        manifest_file_count,
        payload_guard_match,
        skin_installed,
        live_guard_match,
        active_profile_slug,
        profile_count,
        gta_payload_available,
        gta_installed,
        hollyman_installed,
        conflict_note,
        shortcut_exists,
        bundles,
        all_required_bundles_patched,
        can_restore,
        stadium_pack,
    }
}

pub fn snapshot(ctx: &Context<'_>, state: &mut State) -> Snapshot {
    snapshot_with_payload(ctx, state, None)
}
