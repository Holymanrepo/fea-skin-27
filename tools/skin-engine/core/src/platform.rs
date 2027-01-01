use std::path::{Path, PathBuf};

use serde::{Deserialize, Serialize};

#[derive(Clone, Copy, Debug, PartialEq, Eq, Hash, Serialize, Deserialize)]
#[serde(rename_all = "lowercase")]
pub enum Platform {
    Win,
    Linux,
    Mac,
}

impl Platform {
    /// The platform this build runs on.
    pub fn current() -> Option<Self> {
        if cfg!(windows) {
            Some(Platform::Win)
        } else if cfg!(target_os = "linux") {
            Some(Platform::Linux)
        } else if cfg!(target_os = "macos") {
            Some(Platform::Mac)
        } else {
            None
        }
    }

    /// Key used in manifests, baselines and asset names.
    pub fn key(self) -> &'static str {
        match self {
            Platform::Win => "win",
            Platform::Linux => "linux",
            Platform::Mac => "mac",
        }
    }

    pub fn label(self) -> &'static str {
        match self {
            Platform::Win => "Windows",
            Platform::Linux => "Linux",
            Platform::Mac => "macOS",
        }
    }

    pub fn parse(value: &str) -> Option<Self> {
        match value.to_ascii_lowercase().as_str() {
            "win" | "windows" => Some(Platform::Win),
            "linux" | "garuda" | "gnu" => Some(Platform::Linux),
            "mac" | "macos" | "osx" => Some(Platform::Mac),
            _ => None,
        }
    }

    /// Bundle folder for a game root.
    /// - Windows: `<root>/fm_Data/StreamingAssets/aa/StandaloneWindows64`
    /// - Linux: `<root>/fm_Data/StreamingAssets/aa/StandaloneLinux64` if present, else `StandaloneWindows64` (Proton/Lutris)
    /// - macOS: `<root>/Contents/Resources/Data/StreamingAssets/aa/StandaloneOSX`
    pub fn bundle_dir(self, game_root: &Path) -> PathBuf {
        match self {
            Platform::Win => game_root
                .join("fm_Data")
                .join("StreamingAssets")
                .join("aa")
                .join("StandaloneWindows64"),
            Platform::Linux => {
                let aa = game_root.join("fm_Data").join("StreamingAssets").join("aa");
                let native = aa.join("StandaloneLinux64");
                if native.is_dir() {
                    native
                } else {
                    aa.join("StandaloneWindows64")
                }
            }
            Platform::Mac => game_root
                .join("Contents")
                .join("Resources")
                .join("Data")
                .join("StreamingAssets")
                .join("aa")
                .join("StandaloneOSX"),
        }
    }
}
