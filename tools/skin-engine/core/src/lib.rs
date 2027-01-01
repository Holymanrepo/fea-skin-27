//! Fea Skin engine for Football Manager 27.
//!
//! This crate holds the code that touches the game install, the user data
//! folder and the skin folder. The command line tool and Tauri desktop shell
//! sit cleanly on top of it.

pub mod apply;
pub mod discover;
pub mod error;
pub mod gamever;
pub mod guard;
pub mod installer;
pub mod journal;
pub mod manifest;
pub mod paths;
pub mod plan;
pub mod platform;
pub mod process;
pub mod profiles;
pub mod report;
pub mod restore;
pub mod shortcut;
pub mod slots;
pub mod stadiums_check;
#[cfg(feature = "updater")]
pub mod stadium_download;
pub mod state;
pub mod status;
pub mod ui_patch;
#[cfg(feature = "updater")]
pub mod update;
pub mod util;
pub mod vdf;

pub use error::{Error, Result};
pub use platform::Platform;

/// Folder name of the skin inside the user's `skins` folder.
pub const SKIN_FOLDER: &str = "fea-27";

/// Delta file, relative to the skin folder.
pub const UI_PATCH_REL_PATH: &str = "patches/fea-ui-patch.json";

/// Environment variable that overrides the engine home folder.
pub const HOME_ENV: &str = "FEA_COMPANION_HOME";
