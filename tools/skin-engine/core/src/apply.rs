//! Applying the Fea UI delta to the game's UnityFS bundles.

use std::path::Path;

use serde::Serialize;

use crate::discover::GameInstall;
use crate::error::{Error, Result};
use crate::process;
use crate::report::Context;
use crate::slots;
use crate::state::State;
use crate::ui_patch;

#[derive(Clone, Debug, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct ApplyReport {
    pub applied: bool,
    pub bundles: Vec<String>,
}

/// Refuses to touch the install while the game holds the bundles open.
pub fn check_game_closed(game: &GameInstall) -> Result<()> {
    if process::game_running(&game.root) {
        Err(Error::GameRunning)
    } else {
        Ok(())
    }
}

/// Applies `patches/fea-ui-patch.json` from `skin_dir` and records the result.
pub fn apply_ui_patch(
    ctx: &Context<'_>,
    game: &GameInstall,
    skin_dir: &Path,
    state: &mut State,
) -> Result<ApplyReport> {
    check_game_closed(game)?;
    let applied = ui_patch::ensure_installed(ctx, game, skin_dir, state)?;
    state.save(&ctx.dirs)?;

    let mut bundles = Vec::new();
    for slot in slots::ALL_SLOTS {
        let name = slot.bundle_name();
        let patched = if name == slots::GAMEWORLD_BUNDLE {
            state.ui_patch_patched_sha.is_some()
        } else {
            state.extra_bundle_patched_shas.contains_key(name)
        };
        if patched {
            bundles.push(name.to_string());
        }
    }

    Ok(ApplyReport { applied, bundles })
}
