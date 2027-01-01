//! Command line front end for the Fea Skin engine.
//!
//! `status`, `patch`, `restore`, `verify`, `install`, `profiles`,
//! `apply-profile`, `snapshot`, `uninstall`, `stadiums`, and `shortcut`.

use std::path::{Path, PathBuf};
use std::process::ExitCode;

use clap::{Args, Parser, Subcommand};

use fea_core::discover::{self, GameInstall};
use fea_core::guard;
use fea_core::installer::{self, InstallOptions};
use fea_core::paths::AppDirs;
use fea_core::profiles;
use fea_core::report::{Context, Silent};
use fea_core::shortcut;
use fea_core::stadiums_check;
use fea_core::state::State;
use fea_core::ui_patch;
use fea_core::{apply, process, restore, status, Error, Platform, Result};

#[derive(Parser)]
#[command(name = "fea-cli", version, about = "Fea Skin engine for Football Manager 27")]
struct Cli {
    #[command(subcommand)]
    command: Command,
}

#[derive(Args, Clone, Debug)]
struct Target {
    /// Football Manager 27 folder. Detected when omitted.
    #[arg(long)]
    game_dir: Option<PathBuf>,
    /// Football Manager 27 user data folder. Detected when omitted.
    #[arg(long)]
    user_dir: Option<PathBuf>,
    /// Folder for state, journal and backups.
    #[arg(long)]
    home: Option<PathBuf>,
    /// Override platform detection (win, linux, or mac).
    #[arg(long)]
    platform: Option<String>,
}

#[derive(Subcommand)]
enum Command {
    /// Show the detected folders and the state of the bundles.
    Status {
        #[command(flatten)]
        target: Target,
        /// Optional payload directory override.
        #[arg(long)]
        payload: Option<PathBuf>,
        /// Print the snapshot as JSON.
        #[arg(long)]
        json: bool,
    },
    /// Apply the Fea UI delta to the game bundles.
    Patch {
        #[command(flatten)]
        target: Target,
        /// Delta file. Defaults to src/patches/fea-ui-patch.json.
        #[arg(long)]
        patch: Option<PathBuf>,
        /// Report what would happen without writing anything.
        #[arg(long)]
        dry_run: bool,
    },
    /// Put the original bundles back from the SHA-256 backup folder.
    Restore {
        #[command(flatten)]
        target: Target,
    },
    /// Check the delta against the installed bundles without writing anything.
    Verify {
        #[command(flatten)]
        target: Target,
        /// Delta file. Defaults to src/patches/fea-ui-patch.json.
        #[arg(long)]
        patch: Option<PathBuf>,
        /// Print the checks as JSON.
        #[arg(long)]
        json: bool,
    },
    /// Full atomic install: payload SHA-256 + guard check + 35-VTA bundle patch + skin swap.
    Install {
        #[command(flatten)]
        target: Target,
        /// Payload directory containing manifest.json & skin/fea-27.
        #[arg(long)]
        payload: Option<PathBuf>,
        /// Club profile slug or clubId (e.g. fenerbahce-kadikoy or 1870).
        #[arg(long)]
        profile: Option<String>,
        /// GTA Skin graphics pack is installed automatically (flag kept for CLI compatibility).
        #[arg(long, default_value_t = true)]
        gta: bool,
        /// Create a desktop shortcut / launcher after install.
        #[arg(long)]
        shortcut: bool,
        /// Skip bundle delta patching (copy skin files only).
        #[arg(long)]
        skin_only: bool,
    },
    /// List club profiles from club-profiles.json.
    Profiles {
        /// Payload directory containing club-profiles.json.
        #[arg(long)]
        payload: Option<PathBuf>,
        /// Filter by league slug.
        #[arg(long)]
        league: Option<String>,
        /// Search filter (name, slug, clubId).
        #[arg(long)]
        search: Option<String>,
        /// Print as JSON.
        #[arg(long)]
        json: bool,
    },
    /// Apply a club theme profile atomically to an installed fea-27 skin.
    ApplyProfile {
        #[command(flatten)]
        target: Target,
        /// Club profile slug, clubId, or alias.
        slug_or_id: String,
        /// Payload directory containing club-profiles.json.
        #[arg(long)]
        payload: Option<PathBuf>,
    },
    /// Capture a clean snapshot of the 5 target bundles.
    Snapshot {
        #[command(flatten)]
        target: Target,
        /// Overwrite an existing snapshot.
        #[arg(long)]
        force: bool,
    },
    /// Restore patched bundles to vanilla and remove fea-27 skin files.
    Uninstall {
        #[command(flatten)]
        target: Target,
        /// Also remove optional graphics/gta-skin (never touches FEA-Stadiums).
        #[arg(long)]
        gta: bool,
    },
    /// Inspect the separate ~1.65 GiB FEA-Stadiums graphics pack.
    Stadiums {
        #[command(flatten)]
        target: Target,
        /// Custom path to inspect instead of <user_dir>/graphics/FEA-Stadiums.
        #[arg(long)]
        path: Option<PathBuf>,
        /// Print as JSON.
        #[arg(long)]
        json: bool,
    },
    /// Create a desktop shortcut / launcher for FEA-27 Companion.
    Shortcut {
        #[command(flatten)]
        target: Target,
        /// Target executable/script path (defaults to current executable).
        #[arg(long)]
        exe: Option<PathBuf>,
    },
}

fn resolve_dirs(target: &Target) -> Result<AppDirs> {
    match &target.home {
        Some(path) => Ok(AppDirs::at(path)),
        None => AppDirs::default_location(),
    }
}

fn resolve_platform(target: &Target) -> Result<Platform> {
    if let Some(value) = &target.platform {
        Platform::parse(value).ok_or_else(|| Error::other(format!("Unknown platform: {value}")))
    } else {
        Platform::current().ok_or_else(|| Error::other("Could not detect the platform."))
    }
}

fn open_state(target: &Target) -> Result<(State, Context<'static>)> {
    let dirs = resolve_dirs(target)?;
    dirs.ensure()?;
    let platform = resolve_platform(target)?;
    let reporter: &'static Silent = &Silent;
    let ctx = Context::new(dirs, platform, env!("CARGO_PKG_VERSION"), reporter);
    let mut state = State::load(&ctx.dirs);
    if let Some(game_dir) = &target.game_dir {
        state.game_dir = Some(game_dir.clone());
    }
    if let Some(user_dir) = &target.user_dir {
        state.user_dir = Some(user_dir.clone());
    }
    Ok((state, ctx))
}

fn select_game(ctx: &Context<'_>, state: &mut State, target: &Target) -> Result<GameInstall> {
    if let Some(dir) = &target.game_dir {
        return discover::validate_game_dir(dir, ctx.platform).ok_or_else(|| {
            Error::other(format!("{} is not a Football Manager 27 folder.", dir.display()))
        });
    }
    let (game, candidates, _) = status::resolve_folders(ctx, state);
    if let Some(game) = game {
        return Ok(game);
    }
    if candidates.len() > 1 {
        return Err(Error::other(
            "More than one Football Manager 27 install was found. Choose one with --game-dir.",
        ));
    }
    Err(Error::NoGame)
}

fn require_payload(explicit: Option<&Path>) -> Result<PathBuf> {
    guard::resolve_payload_dir(explicit).ok_or_else(|| {
        Error::other("Payload directory not found. Pass --payload <dir> or set FEA27_PAYLOAD_DIR.")
    })
}

fn cmd_status(target: &Target, payload: Option<PathBuf>, json: bool) -> Result<()> {
    let (mut state, ctx) = open_state(target)?;
    let snapshot = status::snapshot_with_payload(&ctx, &mut state, payload.as_deref());
    if json {
        let text = serde_json::to_string_pretty(&snapshot)
            .map_err(|error| Error::other(error.to_string()))?;
        println!("{text}");
        return Ok(());
    }
    println!("platform: {}", snapshot.platform.label());
    println!(
        "gameDir: {}",
        snapshot
            .game_dir
            .as_ref()
            .map(|path| path.display().to_string())
            .unwrap_or_else(|| "-".into())
    );
    println!(
        "userDir: {}",
        snapshot
            .user_dir
            .as_ref()
            .map(|path| path.display().to_string())
            .unwrap_or_else(|| "-".into())
    );
    println!("skinInstalled: {}", snapshot.skin_installed);
    println!("liveGuardMatch: {}", snapshot.live_guard_match);
    println!("allRequiredBundlesPatched: {}", snapshot.all_required_bundles_patched);
    println!("canRestore: {}", snapshot.can_restore);
    println!("conflict: {}", snapshot.conflict_note);
    for bundle in &snapshot.bundles {
        println!(
            "{:<62} exists={} patched={} backup={}",
            bundle.bundle, bundle.exists, bundle.patched, bundle.backup_available
        );
    }
    Ok(())
}

fn cmd_patch(target: &Target, patch: Option<PathBuf>, dry_run: bool) -> Result<()> {
    let (mut state, ctx) = open_state(target)?;
    let game = select_game(&ctx, &mut state, target)?;
    if process::game_running(&game.root) {
        return Err(Error::GameRunning);
    }

    let patch_path = patch.unwrap_or_else(|| PathBuf::from("src/patches/fea-ui-patch.json"));
    if !patch_path.is_file() {
        return Err(Error::other(format!(
            "Patch file not found: {}",
            patch_path.display()
        )));
    }
    let skin_dir = patch_path
        .parent()
        .and_then(Path::parent)
        .ok_or_else(|| Error::other("The patch file must live inside a 'patches' folder."))?;

    if dry_run {
        let snapshot = status::snapshot(&ctx, &mut state);
        println!("DRY-RUN patch={}", patch_path.display());
        for bundle in &snapshot.bundles {
            println!(
                "{:<62} exists={} patched={} backup={}",
                bundle.bundle, bundle.exists, bundle.patched, bundle.backup_available
            );
        }
        return Ok(());
    }

    let report = apply::apply_ui_patch(&ctx, &game, skin_dir, &mut state)?;
    println!(
        "PATCH applied={} bundles={}",
        report.applied,
        if report.bundles.is_empty() {
            "-".to_string()
        } else {
            report.bundles.join(",")
        }
    );
    Ok(())
}

fn cmd_restore(target: &Target) -> Result<()> {
    let (mut state, ctx) = open_state(target)?;
    let game = select_game(&ctx, &mut state, target)?;
    let report = restore::restore_bundles(&ctx, &game, &mut state)?;
    println!(
        "RESTORE restored={} missingBackup={}",
        if report.restored.is_empty() {
            "-".to_string()
        } else {
            report.restored.join(",")
        },
        if report.missing_backup.is_empty() {
            "-".to_string()
        } else {
            report.missing_backup.join(",")
        }
    );
    if !report.missing_backup.is_empty() {
        return Err(Error::other(
            "A bundle backup is missing. Verify the game files with Steam and restore again.",
        ));
    }
    Ok(())
}

fn cmd_verify(target: &Target, patch: Option<PathBuf>, json: bool) -> Result<()> {
    let (mut state, ctx) = open_state(target)?;
    let game = select_game(&ctx, &mut state, target)?;
    if process::game_running(&game.root) {
        return Err(Error::GameRunning);
    }
    let patch_path = patch.unwrap_or_else(|| PathBuf::from("src/patches/fea-ui-patch.json"));
    if !patch_path.is_file() {
        return Err(Error::other(format!(
            "Patch file not found: {}",
            patch_path.display()
        )));
    }
    let checks = ui_patch::verify_patch_file(&patch_path, &game.bundle_dir)?;
    if json {
        let text = serde_json::to_string_pretty(&checks)
            .map_err(|error| Error::other(error.to_string()))?;
        println!("{text}");
    } else {
        for check in &checks {
            println!(
                "{:<62} {:?} entries={}",
                check.bundle, check.state, check.entries
            );
        }
    }
    Ok(())
}

fn cmd_install(
    target: &Target,
    payload: Option<PathBuf>,
    profile: Option<String>,
    _gta: bool,
    create_shortcut: bool,
    skin_only: bool,
) -> Result<()> {
    let (mut state, ctx) = open_state(target)?;
    if target.game_dir.is_some() || target.user_dir.is_some() {
        state.save(&ctx.dirs)?;
    }
    let payload_dir = require_payload(payload.as_deref())?;
    let report = installer::install_full(
        &ctx,
        &payload_dir,
        InstallOptions {
            profile_slug: profile,
            install_gta_skin: true,
            create_shortcut,
            skin_only,
            shortcut_target_exe: None,
        },
    )?;
    println!("INSTALL_OK version={} guard={} profile={}", report.version, report.guard_match, report.active_profile_slug.as_deref().unwrap_or("default"));
    println!("SKIN_DIR {}", report.skin_dir.display());
    println!("PATCHED_BUNDLES {}", if report.patched_bundles.is_empty() { "-".into() } else { report.patched_bundles.join(",") });
    if let Some(reason) = report.bundle_patch_skipped_reason {
        println!("BUNDLE_NOTE {reason}");
    }
    if let Some(sc) = report.shortcut_path {
        println!("SHORTCUT {}", sc.display());
    }
    Ok(())
}

fn cmd_profiles(
    payload: Option<PathBuf>,
    league: Option<String>,
    search: Option<String>,
    json: bool,
) -> Result<()> {
    let payload_dir = require_payload(payload.as_deref())?;
    let mut list = profiles::load_profiles(&payload_dir)?;
    if let Some(ref l) = league {
        list.retain(|p| p.league.as_deref().is_some_and(|pl| pl.eq_ignore_ascii_case(l)));
    }
    if let Some(ref q) = search {
        let ql = q.to_ascii_lowercase();
        list.retain(|p| {
            p.name.to_ascii_lowercase().contains(&ql)
                || p.slug.to_ascii_lowercase().contains(&ql)
                || p.club_id.is_some_and(|id| id.to_string().contains(&ql))
        });
    }
    if json {
        println!(
            "{}",
            serde_json::to_string_pretty(&list).map_err(|e| Error::other(e.to_string()))?
        );
    } else {
        for p in &list {
            println!(
                "{:<28} | {:<16} | ClubId={:<8} | {}",
                p.slug,
                p.league.as_deref().unwrap_or(&p.category),
                p.club_id.map(|id| id.to_string()).unwrap_or_else(|| "-".into()),
                p.name
            );
        }
        println!("Total: {} profiles", list.len());
    }
    Ok(())
}

fn cmd_apply_profile(target: &Target, slug_or_id: &str, payload: Option<PathBuf>) -> Result<()> {
    let (mut state, ctx) = open_state(target)?;
    let (game, _, _) = status::resolve_folders(&ctx, &mut state);
    let user_dir = state.user_dir.clone().ok_or(Error::NoUserDir)?;
    let payload_dir = require_payload(payload.as_deref())?;
    let list = profiles::load_profiles(&payload_dir)?;
    let applied = profiles::apply_profile_only(
        &ctx,
        &user_dir,
        game.as_ref().map(|g| g.root.as_path()),
        Some(&payload_dir),
        &list,
        slug_or_id,
        &mut state,
    )?;
    println!("PROFILE_APPLIED slug={} name={}", applied.slug, applied.name);
    Ok(())
}

fn cmd_snapshot(target: &Target, force: bool) -> Result<()> {
    let (mut state, ctx) = open_state(target)?;
    let game = select_game(&ctx, &mut state, target)?;
    let count = ui_patch::take_manual_snapshot(&ctx, &game, force)?;
    println!("SNAPSHOT_OK count={count}");
    Ok(())
}

fn cmd_uninstall(target: &Target, gta: bool) -> Result<()> {
    let (mut state, ctx) = open_state(target)?;
    if target.game_dir.is_some() || target.user_dir.is_some() {
        state.save(&ctx.dirs)?;
    }
    let report = installer::uninstall_full(&ctx, gta)?;
    println!(
        "UNINSTALL_OK restored={} skinRemoved={} gtaRemoved={}",
        report.restored_bundles.len(),
        report.skin_removed,
        report.gta_removed
    );
    Ok(())
}

fn cmd_stadiums(target: &Target, path: Option<PathBuf>, json: bool) -> Result<()> {
    let (mut state, ctx) = open_state(target)?;
    let (_, _, _) = status::resolve_folders(&ctx, &mut state);
    let st = stadiums_check::inspect_stadium_pack(
        ctx.platform,
        state.user_dir.as_deref(),
        path.as_deref(),
    );
    if json {
        println!(
            "{}",
            serde_json::to_string_pretty(&st).map_err(|e| Error::other(e.to_string()))?
        );
    } else {
        println!(
            "STADIUM_PACK kind={:?} images={} config={} path={}",
            st.kind,
            st.image_count,
            st.has_config_xml,
            st.path.display()
        );
    }
    Ok(())
}

fn cmd_shortcut(target: &Target, exe: Option<PathBuf>) -> Result<()> {
    let platform = resolve_platform(target)?;
    let target_exe = match exe {
        Some(p) => p,
        None => std::env::current_exe().map_err(|e| Error::other(e.to_string()))?,
    };
    let created = shortcut::create_shortcut(platform, &target_exe)?;
    println!("SHORTCUT_OK {}", created.display());
    Ok(())
}

fn main() -> ExitCode {
    let cli = Cli::parse();
    let result = match cli.command {
        Command::Status {
            target,
            payload,
            json,
        } => cmd_status(&target, payload, json),
        Command::Patch {
            target,
            patch,
            dry_run,
        } => cmd_patch(&target, patch, dry_run),
        Command::Restore { target } => cmd_restore(&target),
        Command::Verify {
            target,
            patch,
            json,
        } => cmd_verify(&target, patch, json),
        Command::Install {
            target,
            payload,
            profile,
            gta,
            shortcut,
            skin_only,
        } => cmd_install(&target, payload, profile, gta, shortcut, skin_only),
        Command::Profiles {
            payload,
            league,
            search,
            json,
        } => cmd_profiles(payload, league, search, json),
        Command::ApplyProfile {
            target,
            slug_or_id,
            payload,
        } => cmd_apply_profile(&target, &slug_or_id, payload),
        Command::Snapshot { target, force } => cmd_snapshot(&target, force),
        Command::Uninstall { target, gta } => cmd_uninstall(&target, gta),
        Command::Stadiums { target, path, json } => cmd_stadiums(&target, path, json),
        Command::Shortcut { target, exe } => cmd_shortcut(&target, exe),
    };
    match result {
        Ok(()) => ExitCode::SUCCESS,
        Err(error) => {
            eprintln!("ERROR [{}] {}", error.code(), error);
            ExitCode::FAILURE
        }
    }
}
