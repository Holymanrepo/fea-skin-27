//! Clean-room UI enhancements for Fea Skin:
//!   1. Left-side UI patch Bar (`7D` | `30D` | localized `Next Fixture`) in `SecondaryNavigationBar`
//!   2. In-game cyclic Tactics Pitch Switcher (`FM Default` + 5 Fea grass styles)
//!      in `TacticalPlannerCollapsablePitchesSingle` & `TacticalPlannerTeamShapePitchHeader`
//!
//! Applies a tiny zero-SI-copyright multi-VTA binary delta (`patches/fea-ui-patch.json`)
//! to the user's own installed `ui-visualtreeassets_assets_gameworldvisualtreeassetpreload.bundle`
//! on Windows or macOS, saving an atomic SHA-256 backup first and restoring the exact original
//! on Restore / Uninstall.

use std::fs;
use std::path::{Path, PathBuf};

use base64::engine::general_purpose::STANDARD as BASE64;
use base64::Engine;
use serde::{Deserialize, Serialize};
use sha2::{Digest, Sha256};

use crate::discover::GameInstall;
use crate::error::{Error, IoContext, Result};
use crate::journal::{BundleJournal, Journal};
use crate::plan;
use crate::report::{Context, Step};
use crate::slots;
use crate::state::State;
use crate::{process, status, util, Platform};

pub const BUNDLE_NAME: &str = crate::slots::GAMEWORLD_BUNDLE;
pub const TILES_BUNDLE_NAME: &str = crate::slots::TILES_BUNDLE;
pub const DELTA_REL_PATH: &str = "patches/fea-ui-patch.json";
const LZ4_BLOCK_SIZE: usize = 128 * 1024;

#[derive(Clone, Debug, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct UiPatchStatus {
    pub enabled: bool,
    pub show_7d: bool,
    pub show_30d: bool,
    pub show_match: bool,
    pub game_detected: bool,
    pub skin_installed: bool,
    pub delta_available: bool,
    pub can_restore: bool,
}

#[derive(Clone, Debug, Deserialize)]
#[serde(rename_all = "camelCase")]
struct VtaDeltaFile {
    pub schema: u32,
    #[serde(default)]
    pub bundle: Option<String>,
    #[serde(default)]
    pub patches: Vec<VtaPatchEntry>,
    #[serde(default)]
    pub bundles: Vec<VtaDeltaBundle>,
}

impl VtaDeltaFile {
    fn into_bundles(self) -> Vec<VtaDeltaBundle> {
        if self.schema >= 3 && !self.bundles.is_empty() {
            self.bundles
        } else if self.schema == 2 {
            if let Some(bundle) = self.bundle {
                if !self.patches.is_empty() {
                    return vec![VtaDeltaBundle {
                        bundle,
                        patches: self.patches,
                    }];
                }
            }
            Vec::new()
        } else {
            Vec::new()
        }
    }
}

#[derive(Clone, Debug, Deserialize)]
#[serde(rename_all = "camelCase")]
struct VtaDeltaBundle {
    pub bundle: String,
    pub patches: Vec<VtaPatchEntry>,
}

#[derive(Clone, Debug, Deserialize)]
#[serde(rename_all = "camelCase")]
struct VtaPatchEntry {
    pub asset_name: String,
    pub path_id: i64,
    pub original_sha256: String,
    pub patched_sha256: String,
    pub ops: Vec<DeltaOp>,
}

#[derive(Clone, Debug, Deserialize)]
#[serde(tag = "op", rename_all = "lowercase")]
enum DeltaOp {
    Copy { offset: usize, len: usize },
    Insert { data: String },
}

fn sha256_hex(bytes: &[u8]) -> String {
    let mut h = Sha256::new();
    h.update(bytes);
    hex::encode(h.finalize())
}

/// CRC32 (IEEE 802.3, reflected polynomial 0xEDB88320) of `data`.
fn crc32(data: &[u8]) -> u32 {
    let table = crc32_table();
    let mut crc = 0xFFFF_FFFFu32;
    for &byte in data {
        crc = (crc >> 8) ^ table[((crc ^ byte as u32) & 0xFF) as usize];
    }
    crc ^ 0xFFFF_FFFF
}

fn crc32_table() -> [u32; 256] {
    let mut table = [0u32; 256];
    for (index, slot) in table.iter_mut().enumerate() {
        let mut value = index as u32;
        for _ in 0..8 {
            value = if value & 1 != 0 {
                (value >> 1) ^ 0xEDB8_8320
            } else {
                value >> 1
            };
        }
        *slot = value;
    }
    table
}

/// Inverse basis of "appending four bytes" over CRC32.
///
/// `crc32` is linear: the difference between `crc32(data || x)` and
/// `crc32(data || 0)` depends only on `x`, not on `data`. `INV[bit]` is the
/// four-byte little-endian value whose appended difference is `1 << bit`, so
/// XOR-ing the entries for every set bit of a wanted difference yields the
/// bytes to append.
const CRC32_INV_BASIS: [u32; 32] = [
    0xdb71_0641, 0x6d93_0ac3, 0xdb26_1586, 0x6d3d_2d4d, 0xda7a_5a9a, 0x6f85_b375,
    0xdf0b_66ea, 0x6567_cb95, 0xcacf_972a, 0x4eee_2815, 0x9ddc_502a, 0xe0c9_a615,
    0x1ae2_4a6b, 0x35c4_94d6, 0x6b89_29ac, 0xd712_5358, 0x7555_a0f1, 0xeaab_41e2,
    0x0e27_8585, 0x1c4f_0b0a, 0x389e_1614, 0x713c_2c28, 0xe278_5850, 0x1f81_b6e1,
    0x3f03_6dc2, 0x7e06_db84, 0xfc0d_b708, 0x236a_6851, 0x46d4_d0a2, 0x8da9_a144,
    0xc022_44c9, 0x5b35_8fd3,
];

/// Four bytes that make the CRC32 of `data || bytes` equal `target`, given
/// `data_crc = crc32(data)`.
fn crc32_fix4(data_crc: u32, target: u32) -> [u8; 4] {
    let table = crc32_table();
    let mut state = data_crc ^ 0xFFFF_FFFF;
    for _ in 0..4 {
        state = (state >> 8) ^ table[(state & 0xFF) as usize];
    }
    let zero_crc = state ^ 0xFFFF_FFFF;
    let delta = target ^ zero_crc;
    let mut value = 0u32;
    for (bit, basis) in CRC32_INV_BASIS.iter().enumerate() {
        if delta & (1 << bit) != 0 {
            value ^= basis;
        }
    }
    value.to_le_bytes()
}

fn find_delta_path(skin_dir: Option<&Path>, bundled_skin: Option<&Path>) -> Option<PathBuf> {
    if let Some(s) = skin_dir {
        let p = s.join(DELTA_REL_PATH);
        if p.is_file() {
            return Some(p);
        }
    }
    if let Some(b) = bundled_skin {
        let p = b.join(DELTA_REL_PATH);
        if p.is_file() {
            return Some(p);
        }
    }
    None
}

fn get_bundle_backup(state: &State, bundle_name: &str) -> Option<String> {
    if bundle_name == BUNDLE_NAME {
        state.ui_patch_backup.clone()
    } else {
        state.extra_bundle_backups.get(bundle_name).cloned()
    }
}

fn get_bundle_patched_sha(state: &State, bundle_name: &str) -> Option<String> {
    if bundle_name == BUNDLE_NAME {
        state.ui_patch_patched_sha.clone()
    } else {
        state.extra_bundle_patched_shas.get(bundle_name).cloned()
    }
}

fn set_bundle_state(state: &mut State, bundle_name: &str, backup_sha: String, patched_sha: String) {
    if bundle_name == BUNDLE_NAME {
        state.ui_patch_backup = Some(backup_sha);
        state.ui_patch_patched_sha = Some(patched_sha);
    } else {
        state.extra_bundle_backups.insert(bundle_name.to_string(), backup_sha);
        state.extra_bundle_patched_shas.insert(bundle_name.to_string(), patched_sha);
    }
}

#[derive(Clone, Debug, Default, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct TransactionalPatchOutcome {
    pub patched_bundles: Vec<String>,
    pub skipped_reason: Option<String>,
}

/// Captures a clean snapshot of all 5 plan bundles into `backups/originals` and `backups/<platform>/<sha>.bundle`.
pub fn take_manual_snapshot(
    ctx: &Context<'_>,
    game: &GameInstall,
    overwrite: bool,
) -> Result<usize> {
    if process::game_running(&game.root) {
        return Err(Error::GameRunning);
    }
    if !util::probe_writable(&game.bundle_dir) {
        return Err(Error::NotWritable {
            path: game.bundle_dir.clone(),
            hint: "Run as Administrator or check folder permissions.".into(),
        });
    }
    ctx.dirs.ensure()?;
    let originals_dir = ctx.dirs.originals_dir();
    let existing = slots::ALL_SLOTS
        .iter()
        .any(|s| originals_dir.join(s.bundle_name()).is_file());
    if existing && !overwrite {
        return Ok(slots::ALL_SLOTS
            .iter()
            .filter(|s| originals_dir.join(s.bundle_name()).is_file())
            .count());
    }

    let mut copied = 0usize;
    let mut entries = Vec::new();
    for slot in slots::ALL_SLOTS {
        let bn = slot.bundle_name();
        let src = game.bundle_dir.join(bn);
        if !src.is_file() {
            continue;
        }
        let bytes = fs::read(&src).ctx(|| format!("Could not read {}", src.display()))?;
        let sha = sha256_hex(&bytes);

        let orig_dst = originals_dir.join(bn);
        util::write_atomic(&orig_dst, &bytes)?;
        let sha_dst = ctx.dirs.backup_file(ctx.platform, &sha);
        if !sha_dst.is_file() {
            util::write_atomic(&sha_dst, &bytes)?;
        }
        entries.push(serde_json::json!({
            "bundle": bn,
            "sha256": sha,
            "size": bytes.len()
        }));
        copied += 1;
    }

    let meta = serde_json::json!({
        "schema": 1,
        "version": ctx.app_version,
        "takenAt": util::format_utc(util::now_unix()),
        "gameDir": game.root,
        "bundleCount": copied,
        "bundles": entries
    });
    let meta_bytes = serde_json::to_vec_pretty(&meta)
        .map_err(|e| Error::other(e.to_string()))?;
    util::write_atomic(&originals_dir.join("snapshot.json"), &meta_bytes)?;
    ctx.log(format!("Saved {copied} bundle snapshot(s) to {}", originals_dir.display()));
    Ok(copied)
}

/// Transactional, fail-closed bundle patcher for `install_full`.
///
/// 1. Saves vanilla snapshots (`originals/` + `<sha256>.bundle`) before any write.
/// 2. Computes and verifies every patched bundle in memory before writing any byte.
/// 3. Records `journal.json`, writes atomically, verifies on-disk SHA-256, and
///    automatically rolls back all written bundles if any write or check fails.
pub fn patch_bundles_transactional(
    ctx: &Context<'_>,
    game: &GameInstall,
    delta_path: &Path,
    state: &mut State,
    allow_macos_uss_fallback: bool,
) -> Result<TransactionalPatchOutcome> {
    if process::game_running(&game.root) {
        return Err(Error::GameRunning);
    }
    if !util::probe_writable(&game.bundle_dir) {
        return Err(Error::NotWritable {
            path: game.bundle_dir.clone(),
            hint: "Close FM27 or run with write permissions to the game folder.".into(),
        });
    }

    let delta_text = fs::read_to_string(delta_path)
        .ctx(|| format!("Could not read {}", delta_path.display()))?;
    let delta_file: VtaDeltaFile = serde_json::from_str(&delta_text)
        .map_err(|e| Error::other(format!("Invalid Fea UI delta file: {e}")))?;
    let target_bundles = delta_file.into_bundles();
    if target_bundles.is_empty() {
        return Ok(TransactionalPatchOutcome::default());
    }

    ctx.progress(Step::BackingUp, "Preparing bundle snapshots", 40.0, true);

    struct PlannedWrite {
        bundle_name: String,
        bundle_path: PathBuf,
        vanilla_sha: String,
        backup_path: PathBuf,
        patched_bytes: Vec<u8>,
        patched_sha: String,
    }

    let mut planned: Vec<PlannedWrite> = Vec::new();
    let mut already_ok: Vec<String> = Vec::new();
    let mut mismatched: Vec<String> = Vec::new();

    // Ensure non-patched slots (e.g. intro/match) also have a vanilla snapshot if missing
    for slot in slots::ALL_SLOTS {
        let bn = slot.bundle_name();
        let src = game.bundle_dir.join(bn);
        let orig_dst = ctx.dirs.originals_dir().join(bn);
        if src.is_file() && !orig_dst.is_file() && get_bundle_patched_sha(state, bn).is_none() {
            let bytes = fs::read(&src).ctx(|| format!("Could not read {}", src.display()))?;
            let sha = sha256_hex(&bytes);
            util::write_atomic(&orig_dst, &bytes)?;
            let sha_dst = ctx.dirs.backup_file(ctx.platform, &sha);
            if !sha_dst.is_file() {
                util::write_atomic(&sha_dst, &bytes)?;
            }
        }
    }

    for delta in &target_bundles {
        if delta.patches.is_empty() {
            continue;
        }
        let bundle_path = game.bundle_dir.join(&delta.bundle);
        if !bundle_path.is_file() {
            mismatched.push(delta.bundle.clone());
            continue;
        }

        let on_disk_bytes = fs::read(&bundle_path)
            .ctx(|| format!("Could not read {}", bundle_path.display()))?;
        let on_disk_sha = sha256_hex(&on_disk_bytes);

        let existing_backup_sha = get_bundle_backup(state, &delta.bundle);
        let (base_bytes, recorded_vanilla_sha, should_save_backup) =
            if get_bundle_patched_sha(state, &delta.bundle).as_deref() == Some(on_disk_sha.as_str())
            {
                if let Some(ref backup_sha) = existing_backup_sha {
                    let backup_path = ctx.dirs.backup_file(ctx.platform, backup_sha);
                    if backup_path.is_file() {
                        let b = fs::read(&backup_path)
                            .ctx(|| format!("Could not read backup {}", backup_path.display()))?;
                        (b, backup_sha.clone(), true)
                    } else {
                        (on_disk_bytes.clone(), backup_sha.clone(), false)
                    }
                } else {
                    (on_disk_bytes.clone(), on_disk_sha.clone(), false)
                }
            } else {
                (on_disk_bytes.clone(), on_disk_sha.clone(), true)
            };

        let patched_bytes = match patch_unityfs_bundle(&base_bytes, delta) {
            Ok(bytes) => bytes,
            Err(err) => {
                ctx.log(format!(
                    "Bundle VTA verification mismatch for {}: {err}",
                    delta.bundle
                ));
                mismatched.push(delta.bundle.clone());
                continue;
            }
        };

        let patched_sha = sha256_hex(&patched_bytes);
        if patched_sha == on_disk_sha {
            // Already patched identically on disk
            set_bundle_state(state, &delta.bundle, recorded_vanilla_sha, patched_sha);
            already_ok.push(delta.bundle.clone());
            continue;
        }

        let backup_path = ctx.dirs.backup_file(ctx.platform, &recorded_vanilla_sha);
        if should_save_backup {
            if !backup_path.is_file() {
                util::write_atomic(&backup_path, &base_bytes)?;
            }
            let orig_dst = ctx.dirs.originals_dir().join(&delta.bundle);
            if !orig_dst.is_file() {
                util::write_atomic(&orig_dst, &base_bytes)?;
            }
        }

        planned.push(PlannedWrite {
            bundle_name: delta.bundle.clone(),
            bundle_path,
            vanilla_sha: recorded_vanilla_sha,
            backup_path,
            patched_bytes,
            patched_sha,
        });
    }

    if !mismatched.is_empty() {
        if ctx.platform == Platform::Mac && allow_macos_uss_fallback {
            let reason = format!(
                "StandaloneOSX VTA hash farki ({}): 22 USS + kulup temasi uygulandi, macOS bundle dosyalari vanilla korundu.",
                mismatched.join(", ")
            );
            ctx.log(&reason);
            return Ok(TransactionalPatchOutcome {
                patched_bundles: already_ok,
                skipped_reason: Some(reason),
            });
        }
        return Err(Error::Blocked { names: mismatched });
    }

    if planned.is_empty() {
        state.ui_patch_enabled = !already_ok.is_empty();
        return Ok(TransactionalPatchOutcome {
            patched_bundles: already_ok,
            skipped_reason: None,
        });
    }

    // Write journal before mutating any live bundle
    let mut journal = Journal::load(&ctx.dirs);
    for item in &planned {
        journal.record(BundleJournal {
            bundle: item.bundle_name.clone(),
            original_sha256: item.vanilla_sha.clone(),
            patched_sha256: None,
            backup_path: item.backup_path.to_string_lossy().into_owned(),
        });
    }
    journal.save(&ctx.dirs)?;

    ctx.progress(Step::Swapping, "Applying 35-VTA bundle delta", 65.0, false);

    let mut written: Vec<&PlannedWrite> = Vec::new();
    for item in &planned {
        let write_ok = (|| -> Result<()> {
            util::write_atomic(&item.bundle_path, &item.patched_bytes)?;
            let actual = util::sha256_file(&item.bundle_path, |_| {})?;
            if actual != item.patched_sha {
                return Err(Error::HashMismatch {
                    name: item.bundle_name.clone(),
                    expected: item.patched_sha.clone(),
                    actual,
                });
            }
            Ok(())
        })();

        if let Err(err) = write_ok {
            ctx.log(format!(
                "Bundle write failed for {}; rolling back {} bundle(s): {err}",
                item.bundle_name,
                written.len()
            ));
            for prev in written.iter().rev() {
                if let Ok(orig) = fs::read(&prev.backup_path) {
                    let _ = util::write_atomic(&prev.bundle_path, &orig);
                }
            }
            return Err(err);
        }

        journal.mark_patched(&item.bundle_name, &item.patched_sha);
        let _ = journal.save(&ctx.dirs);
        set_bundle_state(
            state,
            &item.bundle_name,
            item.vanilla_sha.clone(),
            item.patched_sha.clone(),
        );
        ctx.log(format!(
            "Patched {} (sha256={}...)",
            item.bundle_name,
            &item.patched_sha[..12]
        ));
        written.push(item);
    }

    state.ui_patch_enabled = true;
    let mut all_patched = already_ok;
    all_patched.extend(planned.into_iter().map(|p| p.bundle_name));

    Ok(TransactionalPatchOutcome {
        patched_bundles: all_patched,
        skipped_reason: None,
    })
}

/// Automatically applies the built-in Fea UI enhancements (UI patch bar,
/// cyclic Tactics Pitch Switcher, and Retro FEA TV Portal layout) during `install` / `install_local_skin`.
/// Uses existing vanilla backups when upgrading from an earlier Fea patch.
pub fn ensure_installed(
    ctx: &Context<'_>,
    game: &GameInstall,
    skin_dir: &Path,
    state: &mut State,
) -> Result<bool> {
    if process::game_running(&game.root) || !util::probe_writable(&game.bundle_dir) {
        return Ok(false);
    }
    let Some(delta_path) = find_delta_path(Some(skin_dir), None) else {
        return Ok(false);
    };

    let delta_text = fs::read_to_string(&delta_path)
        .ctx(|| format!("Could not read {}", delta_path.display()))?;
    let delta_file: VtaDeltaFile = serde_json::from_str(&delta_text)
        .map_err(|e| Error::other(format!("Invalid Fea UI delta file: {e}")))?;
    let target_bundles = delta_file.into_bundles();
    if target_bundles.is_empty() {
        return Ok(false);
    }

    let mut applied_any = false;
    for delta in &target_bundles {
        if delta.patches.is_empty() {
            continue;
        }
        let bundle_path = game.bundle_dir.join(&delta.bundle);
        if !bundle_path.is_file() {
            continue;
        }

        let on_disk_bytes = fs::read(&bundle_path)
            .ctx(|| format!("Could not read {}", bundle_path.display()))?;
        let on_disk_sha = sha256_hex(&on_disk_bytes);

        // Choose base bundle: if on-disk is our previous patch and we still have the
        // clean vanilla backup, upgrade cleanly from that backup. If an earlier alpha
        // build pruned the backup, fall through to on-disk bytes so self-healing can
        // keep already-current assets and patch any newly added vanilla assets!
        let existing_backup_sha = get_bundle_backup(state, &delta.bundle);
        let (base_bytes, recorded_vanilla_sha, should_save_backup) =
            if get_bundle_patched_sha(state, &delta.bundle).as_deref() == Some(on_disk_sha.as_str())
            {
                if let Some(ref backup_sha) = existing_backup_sha {
                    let backup_path = ctx.dirs.backup_file(ctx.platform, backup_sha);
                    if backup_path.is_file() {
                        let b = fs::read(&backup_path)
                            .ctx(|| format!("Could not read backup {}", backup_path.display()))?;
                        (b, backup_sha.clone(), true)
                    } else {
                        (on_disk_bytes, backup_sha.clone(), false)
                    }
                } else {
                    (on_disk_bytes, on_disk_sha.clone(), false)
                }
            } else {
                (on_disk_bytes, on_disk_sha.clone(), true)
            };

        let patched_bytes = match patch_unityfs_bundle(&base_bytes, delta) {
            Ok(bytes) => bytes,
            Err(err) => {
                ctx.log(format!(
                    "Skipped built-in UI enhancements for {}: {err}",
                    delta.bundle
                ));
                continue;
            }
        };
        let patched_sha = sha256_hex(&patched_bytes);
        if patched_sha == on_disk_sha {
            applied_any = true;
            continue;
        }

        // Back up clean vanilla bundle atomically before swapping (only when base is vanilla)
        if should_save_backup {
            let backup_path = ctx.dirs.backup_file(ctx.platform, &recorded_vanilla_sha);
            if !backup_path.is_file() {
                util::write_atomic(&backup_path, &base_bytes)?;
            }
        }

        util::write_atomic(&bundle_path, &patched_bytes)?;
        set_bundle_state(state, &delta.bundle, recorded_vanilla_sha, patched_sha);
        applied_any = true;
        ctx.log(format!(
            "Applied Fea UI enhancements to {}",
            bundle_path.display()
        ));
    }

    if applied_any {
        state.ui_patch_enabled = true;
    }
    Ok(applied_any)
}

pub fn status(ctx: &Context<'_>, bundled_skin: Option<&Path>) -> UiPatchStatus {
    let mut state = State::load(&ctx.dirs);
    let (game, _, _) = status::resolve_folders(ctx, &mut state);
    let skin_dir = state.user_dir.as_deref().map(plan::skin_dir);
    let skin_installed = skin_dir.as_deref().is_some_and(|s| s.join("skin.json").is_file());
    let delta_available = find_delta_path(skin_dir.as_deref(), bundled_skin).is_some();
    let can_restore = state
        .ui_patch_backup
        .as_deref()
        .is_some_and(|h| ctx.dirs.backup_file(ctx.platform, h).is_file());

    let enabled = if let Some(ref g) = game {
        let bpath = g.bundle_dir.join(BUNDLE_NAME);
        if let (Some(patched_sha), Ok(bytes)) = (state.ui_patch_patched_sha.as_deref(), fs::read(&bpath)) {
            sha256_hex(&bytes) == patched_sha
        } else {
            false
        }
    } else {
        state.ui_patch_enabled
    };

    UiPatchStatus {
        enabled,
        show_7d: true,
        show_30d: true,
        show_match: true,
        game_detected: game.is_some(),
        skin_installed,
        delta_available,
        can_restore,
    }
}

pub fn set_enabled(
    ctx: &Context<'_>,
    enabled: bool,
    bundled_skin: Option<&Path>,
) -> Result<UiPatchStatus> {
    ctx.dirs.ensure()?;
    let mut state = State::load(&ctx.dirs);
    let (game, _, _) = status::resolve_folders(ctx, &mut state);
    let game = game.ok_or(Error::NoGame)?;
    if process::game_running(&game.root) {
        return Err(Error::GameRunning);
    }

    if enabled {
        let skin_dir = state
            .user_dir
            .as_deref()
            .map(plan::skin_dir)
            .filter(|s| s.join(DELTA_REL_PATH).is_file())
            .or_else(|| bundled_skin.map(Path::to_path_buf))
            .ok_or_else(|| Error::other("Fea UI delta file is missing. Reinstall the skin first."))?;
        ensure_installed(ctx, &game, &skin_dir, &mut state)?;
        state.save(&ctx.dirs)?;
    } else {
        restore_bundle_inner(ctx, &game, &mut state)?;
        state.ui_patch_enabled = false;
        state.save(&ctx.dirs)?;
    }
    Ok(status(ctx, bundled_skin))
}

#[derive(Clone, Debug, Default)]
pub struct UiPatchRestoreOutcome {
    pub restored: Vec<String>,
    pub missing_backup: Vec<String>,
}

/// Called by `restore::restore` and `restore::uninstall` so original game files are always put back.
/// Never aborts uninstall/restore if an earlier alpha pruned a backup — reports any missing backup gracefully instead.
pub fn restore_if_patched(
    ctx: &Context<'_>,
    game: &GameInstall,
    state: &mut State,
) -> Result<UiPatchRestoreOutcome> {
    if state.ui_patch_patched_sha.is_none()
        && state.extra_bundle_patched_shas.is_empty()
        && !state.ui_patch_enabled
    {
        return Ok(UiPatchRestoreOutcome::default());
    }
    let outcome = restore_bundles_graceful(ctx, game, state)?;
    state.ui_patch_enabled = false;
    Ok(outcome)
}

enum OneRestore {
    Restored,
    MissingBackup,
    NotNeeded,
}

fn restore_one_bundle(
    ctx: &Context<'_>,
    game: &GameInstall,
    bundle_name: &str,
    backup_sha: Option<&str>,
    patched_sha: Option<&str>,
) -> Result<OneRestore> {
    let bundle_path = game.bundle_dir.join(bundle_name);
    if !bundle_path.is_file() {
        return Ok(OneRestore::NotNeeded);
    }
    let on_disk = fs::read(&bundle_path)
        .ctx(|| format!("Could not read {}", bundle_path.display()))?;
    let on_disk_sha = sha256_hex(&on_disk);
    if patched_sha != Some(on_disk_sha.as_str()) {
        // Already vanilla or replaced by the game — no backup needed.
        return Ok(OneRestore::NotNeeded);
    }
    let orig_fallback = ctx.dirs.originals_dir().join(bundle_name);
    let backup_path = if let Some(sha) = backup_sha {
        let p = ctx.dirs.backup_file(ctx.platform, sha);
        if p.is_file() {
            p
        } else if orig_fallback.is_file() {
            orig_fallback
        } else {
            return Ok(OneRestore::MissingBackup);
        }
    } else if orig_fallback.is_file() {
        orig_fallback
    } else {
        return Ok(OneRestore::MissingBackup);
    };
    let orig = fs::read(&backup_path)
        .ctx(|| format!("Could not read backup {}", backup_path.display()))?;
    util::write_atomic(&bundle_path, &orig)?;
    Ok(OneRestore::Restored)
}

fn restore_bundles_graceful(
    ctx: &Context<'_>,
    game: &GameInstall,
    state: &mut State,
) -> Result<UiPatchRestoreOutcome> {
    let mut outcome = UiPatchRestoreOutcome::default();

    match restore_one_bundle(
        ctx,
        game,
        BUNDLE_NAME,
        state.ui_patch_backup.as_deref(),
        state.ui_patch_patched_sha.as_deref(),
    )? {
        OneRestore::Restored => {
            outcome.restored.push(BUNDLE_NAME.to_string());
            state.ui_patch_patched_sha = None;
        }
        OneRestore::MissingBackup => {
            outcome.missing_backup.push(BUNDLE_NAME.to_string());
        }
        OneRestore::NotNeeded => {
            state.ui_patch_patched_sha = None;
        }
    }

    let extra_keys: Vec<String> = state.extra_bundle_patched_shas.keys().cloned().collect();
    for bname in extra_keys {
        let backup_sha = state.extra_bundle_backups.get(&bname).cloned();
        let patched_sha = state.extra_bundle_patched_shas.get(&bname).cloned();
        match restore_one_bundle(
            ctx,
            game,
            &bname,
            backup_sha.as_deref(),
            patched_sha.as_deref(),
        )? {
            OneRestore::Restored => {
                outcome.restored.push(bname.clone());
                state.extra_bundle_patched_shas.remove(&bname);
            }
            OneRestore::MissingBackup => {
                outcome.missing_backup.push(bname);
            }
            OneRestore::NotNeeded => {
                state.extra_bundle_patched_shas.remove(&bname);
            }
        }
    }

    Ok(outcome)
}

fn restore_bundle_inner(ctx: &Context<'_>, game: &GameInstall, state: &mut State) -> Result<bool> {
    let outcome = restore_bundles_graceful(ctx, game, state)?;
    if let Some(missing) = outcome.missing_backup.first() {
        return Err(Error::other(format!(
            "The original game bundle backup for {missing} is missing. Use Steam / Xbox Verify Game Files to restore it."
        )));
    }
    Ok(!outcome.restored.is_empty())
}

// ============================================================================
// Pure-Rust UnityFS v8 + SerializedFile v22 Multi-VTA Surgical Delta Patcher
// ============================================================================

fn read_cstr(buf: &[u8], pos: &mut usize) -> Result<String> {
    let end = buf[*pos..]
        .iter()
        .position(|&b| b == 0)
        .ok_or_else(|| Error::other("Unexpected EOF reading UnityFS string"))?;
    let s = std::str::from_utf8(&buf[*pos..*pos + end])
        .map_err(|_| Error::other("Invalid UTF-8 in UnityFS header"))?
        .to_string();
    *pos += end + 1;
    Ok(s)
}

fn read_u16_be(buf: &[u8], pos: &mut usize) -> Result<u16> {
    let b: [u8; 2] = buf
        .get(*pos..*pos + 2)
        .ok_or_else(|| Error::other("Unexpected EOF reading u16"))?
        .try_into()
        .unwrap();
    *pos += 2;
    Ok(u16::from_be_bytes(b))
}

fn read_u32_be(buf: &[u8], pos: &mut usize) -> Result<u32> {
    let b: [u8; 4] = buf
        .get(*pos..*pos + 4)
        .ok_or_else(|| Error::other("Unexpected EOF reading u32"))?
        .try_into()
        .unwrap();
    *pos += 4;
    Ok(u32::from_be_bytes(b))
}

fn read_u64_be(buf: &[u8], pos: &mut usize) -> Result<u64> {
    let b: [u8; 8] = buf
        .get(*pos..*pos + 8)
        .ok_or_else(|| Error::other("Unexpected EOF reading u64"))?
        .try_into()
        .unwrap();
    *pos += 8;
    Ok(u64::from_be_bytes(b))
}

fn apply_delta_ops(orig: &[u8], ops: &[DeltaOp]) -> Result<Vec<u8>> {
    let mut out = Vec::with_capacity(orig.len() + 8192);
    for op in ops {
        match op {
            DeltaOp::Copy { offset, len } => {
                let end = offset
                    .checked_add(*len)
                    .ok_or_else(|| Error::other("Delta copy overflow"))?;
                let slice = orig
                    .get(*offset..end)
                    .ok_or_else(|| Error::other("Delta copy out of bounds"))?;
                out.extend_from_slice(slice);
            }
            DeltaOp::Insert { data } => {
                let bytes = BASE64
                    .decode(data)
                    .map_err(|e| Error::other(format!("Invalid base64 in delta: {e}")))?;
                out.extend_from_slice(&bytes);
            }
        }
    }
    Ok(out)
}

fn patch_unityfs_bundle(raw: &[u8], delta: &VtaDeltaBundle) -> Result<Vec<u8>> {
    let mut pos = 0usize;
    let sig = read_cstr(raw, &mut pos)?;
    if sig != "UnityFS" {
        return Err(Error::other(format!("Unexpected bundle signature: {sig}")));
    }
    let version = read_u32_be(raw, &mut pos)?;
    let version_player = read_cstr(raw, &mut pos)?;
    let version_engine = read_cstr(raw, &mut pos)?;
    let _size = read_u64_be(raw, &mut pos)?;
    let csize = read_u32_be(raw, &mut pos)? as usize;
    let usize_info = read_u32_be(raw, &mut pos)? as usize;
    let flags = read_u32_be(raw, &mut pos)?;

    if version >= 7 || (flags & 0x200) != 0 {
        pos = (pos + 15) & !15;
    }

    let info_at_end = (flags & 0x80) != 0;
    let info_comp = flags & 0x3F;
    let info_slice = if info_at_end {
        raw.get(raw.len().saturating_sub(csize)..)
    } else {
        raw.get(pos..pos + csize)
    }
    .ok_or_else(|| Error::other("UnityFS blocks info out of bounds"))?;

    let blocks_info = match info_comp {
        0 => info_slice.to_vec(),
        2 | 3 => lz4_flex::block::decompress(info_slice, usize_info)
            .map_err(|e| Error::other(format!("UnityFS LZ4 blocks info decompress failed: {e}")))?,
        other => {
            return Err(Error::other(format!(
                "Unsupported UnityFS blocks info compression: {other}"
            )))
        }
    };

    let mut bp = 0usize;
    if blocks_info.len() < 20 {
        return Err(Error::other("Truncated UnityFS blocks info"));
    }
    let hash_bytes: [u8; 16] = blocks_info[0..16].try_into().unwrap();
    bp += 16;
    let block_count = read_u32_be(&blocks_info, &mut bp)? as usize;
    let mut blocks = Vec::with_capacity(block_count);
    let mut total_uncompressed = 0usize;
    for _ in 0..block_count {
        let u = read_u32_be(&blocks_info, &mut bp)? as usize;
        let c = read_u32_be(&blocks_info, &mut bp)? as usize;
        let fl = read_u16_be(&blocks_info, &mut bp)?;
        total_uncompressed += u;
        blocks.push((u, c, fl));
    }
    let node_count = read_u32_be(&blocks_info, &mut bp)? as usize;
    if node_count != 1 {
        return Err(Error::other(format!(
            "Expected single CAB node in bundle, found {node_count}"
        )));
    }
    let node_off = read_u64_be(&blocks_info, &mut bp)?;
    let _node_sz = read_u64_be(&blocks_info, &mut bp)?;
    let node_flags = read_u32_be(&blocks_info, &mut bp)?;
    let node_path = read_cstr(&blocks_info, &mut bp)?;
    if node_off != 0 {
        return Err(Error::other("Unexpected non-zero CAB offset in UnityFS"));
    }

    let mut data_pos = if info_at_end { pos } else { pos + csize };
    if (flags & 0x200) != 0 {
        data_pos = (data_pos + 15) & !15;
    }

    // Decompress CAB payload
    let mut cab = Vec::with_capacity(total_uncompressed + 262_144);
    for (u, c, fl) in blocks {
        let chunk = raw
            .get(data_pos..data_pos + c)
            .ok_or_else(|| Error::other("UnityFS block data truncated"))?;
        data_pos += c;
        match fl & 0x3F {
            0 => cab.extend_from_slice(chunk),
            2 | 3 => {
                let dec = lz4_flex::block::decompress(chunk, u)
                    .map_err(|e| Error::other(format!("UnityFS block decompress failed: {e}")))?;
                cab.extend_from_slice(&dec);
            }
            other => {
                return Err(Error::other(format!(
                    "Unsupported UnityFS data block compression: {other}"
                )))
            }
        }
    }

    // Parse SerializedFile v22 header (little-endian)
    if cab.len() < 48 {
        return Err(Error::other("SerializedFile too small"));
    }
    // Addressables catalog stores the CRC32 of the original uncompressed
    // content and passes it to AssetBundle.LoadFromFileAsync. Remember it so
    // the patched bundle can keep the same value without touching catalog.bin.
    let base_crc = crc32(&cab);
    let sf_ver = u32::from_be_bytes(cab[8..12].try_into().unwrap());
    let sf_endian = cab[16];
    if sf_ver < 22 || sf_endian != 0 {
        return Err(Error::other(format!(
            "Unsupported SerializedFile header (version={sf_ver}, endian={sf_endian})"
        )));
    }
    let file_size = u64::from_be_bytes(cab[24..32].try_into().unwrap()) as usize;
    let data_offset = u64::from_be_bytes(cab[32..40].try_into().unwrap()) as usize;
    if file_size > cab.len() || data_offset >= file_size {
        return Err(Error::other("Corrupt SerializedFile v22 offsets"));
    }

    // Apply every VTA patch entry via 8-byte-aligned append (zero disruption to other 10,285 objects)
    let mut patched_count = 0usize;
    for entry in &delta.patches {
        let pid_le = entry.path_id.to_le_bytes();
        let mut found_entry: Option<(usize, usize, usize)> = None;
        let mut already_patched = false;
        let mut search_from = 48usize;
        while search_from + 20 <= data_offset {
            if let Some(rel) = cab[search_from..data_offset]
                .windows(8)
                .position(|w| w == pid_le)
            {
                let entry_pos = search_from + rel;
                if entry_pos + 20 <= data_offset {
                    let bstart =
                        u64::from_le_bytes(cab[entry_pos + 8..entry_pos + 16].try_into().unwrap())
                            as usize;
                    let bsize =
                        u32::from_le_bytes(cab[entry_pos + 16..entry_pos + 20].try_into().unwrap())
                            as usize;
                    if let Some(abs_start) = data_offset.checked_add(bstart) {
                        if let Some(abs_end) = abs_start.checked_add(bsize) {
                            if abs_end <= cab.len() && bsize > 500 && bsize < 10_000_000 {
                                let obj_sha = sha256_hex(&cab[abs_start..abs_end]);
                                if obj_sha == entry.original_sha256 {
                                    found_entry = Some((entry_pos, abs_start, bsize));
                                    break;
                                } else if obj_sha == entry.patched_sha256 {
                                    already_patched = true;
                                    break;
                                }
                            }
                        }
                    }
                }
                search_from = entry_pos + 1;
            } else {
                break;
            }
        }

        if already_patched {
            continue;
        }

        let (entry_pos, orig_abs, orig_len) = found_entry.ok_or_else(|| {
            Error::other(format!(
                "FM27's {} does not match the supported vanilla version.",
                entry.asset_name
            ))
        })?;

        let patched_obj = apply_delta_ops(&cab[orig_abs..orig_abs + orig_len], &entry.ops)?;
        if sha256_hex(&patched_obj) != entry.patched_sha256 {
            return Err(Error::other(format!(
                "Patched {} checksum verification failed.",
                entry.asset_name
            )));
        }

        while cab.len() % 8 != 0 {
            cab.push(0);
        }
        let new_byte_start = (cab.len() - data_offset) as u64;
        let new_byte_size = patched_obj.len() as u32;
        cab.extend_from_slice(&patched_obj);

        cab[entry_pos + 8..entry_pos + 16].copy_from_slice(&new_byte_start.to_le_bytes());
        cab[entry_pos + 16..entry_pos + 20].copy_from_slice(&new_byte_size.to_le_bytes());
        patched_count += 1;
    }

    if patched_count == 0 {
        return Ok(raw.to_vec());
    }

    // Keep the Addressables CRC (CRC32 of the uncompressed content) equal to
    // the original bundle's value: append four bytes that cancel the change.
    // catalog.bin therefore stays valid for every patched bundle, exactly as
    // it already does for the gameworld and global bundles. The header size
    // field must be final first, because it is part of the hashed content.
    let new_file_size = cab.len() as u64 + 4;
    cab[24..32].copy_from_slice(&new_file_size.to_be_bytes());
    let crc_fix = crc32_fix4(crc32(&cab), base_crc);
    cab.extend_from_slice(&crc_fix);

    // Re-pack into standard UnityFS v8 with 128 KB LZ4 blocks
    let mut new_blocks_meta: Vec<(u32, u32, u16)> = Vec::new();
    let mut compressed_data = Vec::with_capacity(raw.len() + 131_072);
    for chunk in cab.chunks(LZ4_BLOCK_SIZE) {
        let comp = lz4_flex::block::compress(chunk);
        if comp.len() < chunk.len() {
            new_blocks_meta.push((chunk.len() as u32, comp.len() as u32, 0x0002));
            compressed_data.extend_from_slice(&comp);
        } else {
            new_blocks_meta.push((chunk.len() as u32, chunk.len() as u32, 0x0000));
            compressed_data.extend_from_slice(chunk);
        }
    }

    let mut new_bi = Vec::with_capacity(32 + new_blocks_meta.len() * 10 + 32 + node_path.len());
    new_bi.extend_from_slice(&hash_bytes);
    new_bi.extend_from_slice(&(new_blocks_meta.len() as u32).to_be_bytes());
    for (u, c, fl) in &new_blocks_meta {
        new_bi.extend_from_slice(&u.to_be_bytes());
        new_bi.extend_from_slice(&c.to_be_bytes());
        new_bi.extend_from_slice(&fl.to_be_bytes());
    }
    new_bi.extend_from_slice(&1u32.to_be_bytes());
    new_bi.extend_from_slice(&0u64.to_be_bytes());
    new_bi.extend_from_slice(&new_file_size.to_be_bytes());
    new_bi.extend_from_slice(&node_flags.to_be_bytes());
    new_bi.extend_from_slice(node_path.as_bytes());
    new_bi.push(0);

    let comp_bi = lz4_flex::block::compress(&new_bi);
    let out_flags: u32 = 0x242;

    let mut out = Vec::with_capacity(128 + comp_bi.len() + compressed_data.len());
    out.extend_from_slice(b"UnityFS\0");
    out.extend_from_slice(&version.to_be_bytes());
    out.extend_from_slice(version_player.as_bytes());
    out.push(0);
    out.extend_from_slice(version_engine.as_bytes());
    out.push(0);
    let size_pos = out.len();
    out.extend_from_slice(&0u64.to_be_bytes());
    out.extend_from_slice(&(comp_bi.len() as u32).to_be_bytes());
    out.extend_from_slice(&(new_bi.len() as u32).to_be_bytes());
    out.extend_from_slice(&out_flags.to_be_bytes());
    while out.len() % 16 != 0 {
        out.push(0);
    }
    out.extend_from_slice(&comp_bi);
    while out.len() % 16 != 0 {
        out.push(0);
    }
    out.extend_from_slice(&compressed_data);
    let total_size = out.len() as u64;
    out[size_pos..size_pos + 8].copy_from_slice(&total_size.to_be_bytes());

    Ok(out)
}

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize)]
#[serde(rename_all = "camelCase")]
pub enum BundleCheckState {
    Match,
    AlreadyPatched,
    Mismatch,
    Missing,
    NoPatch,
}

#[derive(Clone, Debug, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct BundleCheck {
    pub bundle: String,
    pub state: BundleCheckState,
    pub entries: usize,
}

/// Read-only check of a delta file against the installed bundles.
///
/// Nothing is written. A bundle is `match` when every patched object still has
/// its recorded original SHA-256, `alreadyPatched` when the recorded patched
/// SHAs are on disk, and `mismatch` when the game build or another mod changed
/// an object.
pub fn verify_patch_file(delta_path: &Path, bundle_dir: &Path) -> Result<Vec<BundleCheck>> {
    let text = fs::read_to_string(delta_path)
        .ctx(|| format!("Could not read {}", delta_path.display()))?;
    let delta_file: VtaDeltaFile = serde_json::from_str(&text)
        .map_err(|e| Error::other(format!("Invalid Fea UI delta file: {e}")))?;
    let bundles = delta_file.into_bundles();

    let mut checks = Vec::new();
    for slot in crate::slots::ALL_SLOTS {
        let name = slot.bundle_name();
        let Some(delta) = bundles.iter().find(|bundle| bundle.bundle == name) else {
            checks.push(BundleCheck {
                bundle: name.to_string(),
                state: BundleCheckState::NoPatch,
                entries: 0,
            });
            continue;
        };
        let path = bundle_dir.join(name);
        if !path.is_file() {
            checks.push(BundleCheck {
                bundle: name.to_string(),
                state: BundleCheckState::Missing,
                entries: delta.patches.len(),
            });
            continue;
        }
        let raw = fs::read(&path).ctx(|| format!("Could not read {}", path.display()))?;
        let state = match patch_unityfs_bundle(&raw, delta) {
            Ok(patched) if patched == raw => BundleCheckState::AlreadyPatched,
            Ok(_) => BundleCheckState::Match,
            Err(_) => BundleCheckState::Mismatch,
        };
        checks.push(BundleCheck {
            bundle: name.to_string(),
            state,
            entries: delta.patches.len(),
        });
    }
    Ok(checks)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn crc32_matches_known_vector() {
        assert_eq!(crc32(b"123456789"), 0xCBF4_3926);
        assert_eq!(crc32(b""), 0);
    }

    #[test]
    fn crc32_fix_restores_the_target() {
        let samples: [&[u8]; 4] = [b"", b"a", b"UnityFS sample payload", &[0u8; 4096]];
        for data in samples {
            let target = crc32(data);
            let mut patched = data.to_vec();
            patched.extend_from_slice(b"patched VTA object bytes");
            let fix = crc32_fix4(crc32(&patched), target);
            patched.extend_from_slice(&fix);
            assert_eq!(crc32(&patched), target, "CRC fix failed for {data:?}");
        }
    }
}