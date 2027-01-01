//! Putting the original FM27 bundles back.

use serde::Serialize;

use crate::discover::GameInstall;
use crate::error::{Error, Result};
use crate::process;
use crate::report::Context;
use crate::state::State;
use crate::ui_patch;

#[derive(Clone, Debug, Default, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct RestoreReport {
    pub restored: Vec<String>,
    pub missing_backup: Vec<String>,
}

/// Restores every bundle this engine patched, byte for byte, from the
/// SHA-256-named backup folder.
pub fn restore_bundles(
    ctx: &Context<'_>,
    game: &GameInstall,
    state: &mut State,
) -> Result<RestoreReport> {
    if process::game_running(&game.root) {
        return Err(Error::GameRunning);
    }
    let outcome = ui_patch::restore_if_patched(ctx, game, state)?;
    state.save(&ctx.dirs)?;
    Ok(RestoreReport {
        restored: outcome.restored,
        missing_backup: outcome.missing_backup,
    })
}
