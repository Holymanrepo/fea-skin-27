//! Bundle slots touched by the Fea UI delta.
//!
//! The delta is a set of per-object byte edits. Each edit belongs to one
//! UnityFS bundle, so every bundle is treated as a slot that can be checked,
//! backed up and restored on its own.

use serde::{Deserialize, Serialize};

/// FM27 game world UI visual tree assets (tactics pitch, player faces,
/// secondary navigation bar).
pub const GAMEWORLD_BUNDLE: &str =
    "ui-visualtreeassets_assets_gameworldvisualtreeassetpreload.bundle";
/// FM27 tile layouts.
pub const TILES_BUNDLE: &str = "ui-tileslayouts_assets_all.bundle";
/// FM27 global UI visual tree assets (in-match and substitutes faces).
pub const GLOBAL_BUNDLE: &str =
    "ui-visualtreeassets_assets_globalvisualtreeassetpreload.bundle";
/// FM27 match UI visual tree assets (match board and dugout panels).
pub const MATCH_BUNDLE: &str =
    "ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle";
/// FM27 start screen UI visual tree assets (main menu brand overlay).
pub const INTRO_BUNDLE: &str =
    "ui-visualtreeassets_assets_introvisualtreeassetpreload.bundle";

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "kebab-case")]
pub enum BundleSlot {
    GameWorld,
    Tiles,
    Global,
    Match,
    Intro,
}

impl BundleSlot {
    pub fn bundle_name(self) -> &'static str {
        match self {
            BundleSlot::GameWorld => GAMEWORLD_BUNDLE,
            BundleSlot::Tiles => TILES_BUNDLE,
            BundleSlot::Global => GLOBAL_BUNDLE,
            BundleSlot::Match => MATCH_BUNDLE,
            BundleSlot::Intro => INTRO_BUNDLE,
        }
    }

    pub fn from_bundle_name(name: &str) -> Option<Self> {
        match name {
            GAMEWORLD_BUNDLE => Some(BundleSlot::GameWorld),
            TILES_BUNDLE => Some(BundleSlot::Tiles),
            GLOBAL_BUNDLE => Some(BundleSlot::Global),
            MATCH_BUNDLE => Some(BundleSlot::Match),
            INTRO_BUNDLE => Some(BundleSlot::Intro),
            _ => None,
        }
    }

    pub fn label(self) -> &'static str {
        match self {
            BundleSlot::GameWorld => "gameworld",
            BundleSlot::Tiles => "tiles",
            BundleSlot::Global => "global",
            BundleSlot::Match => "match",
            BundleSlot::Intro => "intro",
        }
    }
}

/// Every bundle the engine knows about, in patch order.
pub const ALL_SLOTS: [BundleSlot; 5] = [
    BundleSlot::GameWorld,
    BundleSlot::Tiles,
    BundleSlot::Global,
    BundleSlot::Match,
    BundleSlot::Intro,
];
