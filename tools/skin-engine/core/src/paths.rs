use std::path::{Path, PathBuf};

use crate::error::{Error, IoContext, Result};
use crate::Platform;

/// Where the app keeps its own state, backups and logs (always isolated outside the repo).
///
/// - Windows: `%LOCALAPPDATA%\FEA-27 Installer`
/// - Linux: `~/.local/share/fea-27-companion`
/// - macOS: `~/Library/Application Support/FEA-27 Companion`
#[derive(Clone, Debug)]
pub struct AppDirs {
    root: PathBuf,
}

impl AppDirs {
    pub fn folder_name(platform: Platform) -> &'static str {
        match platform {
            Platform::Win => "FEA-27 Installer",
            Platform::Linux => "fea-27-companion",
            Platform::Mac => "FEA-27 Companion",
        }
    }

    pub fn for_platform(platform: Platform) -> Result<Self> {
        let base = match platform {
            Platform::Win | Platform::Mac => dirs::data_local_dir().or_else(dirs::data_dir),
            Platform::Linux => dirs::data_local_dir()
                .or_else(|| dirs::home_dir().map(|h| h.join(".local").join("share"))),
        }
        .ok_or_else(|| Error::other("Could not find the local application data folder."))?;
        Ok(Self::at(base.join(Self::folder_name(platform))))
    }

    /// The default location. `FEA_COMPANION_HOME` overrides it for testing.
    pub fn default_location() -> Result<Self> {
        if let Some(custom) = std::env::var_os(crate::HOME_ENV).filter(|v| !v.is_empty()) {
            return Ok(Self::at(PathBuf::from(custom)));
        }
        let platform = Platform::current()
            .ok_or_else(|| Error::other("Unsupported operating system."))?;
        Self::for_platform(platform)
    }

    pub fn at(root: impl Into<PathBuf>) -> Self {
        Self { root: root.into() }
    }

    pub fn root(&self) -> &Path {
        &self.root
    }

    pub fn state_file(&self) -> PathBuf {
        self.root.join("state.json")
    }

    pub fn hash_cache_file(&self) -> PathBuf {
        self.root.join("hash-cache.json")
    }

    pub fn journal_file(&self) -> PathBuf {
        self.root.join("journal.json")
    }

    pub fn manifest_cache(&self) -> PathBuf {
        self.root.join("manifest-cache.json")
    }

    pub fn manifest_cache_sig(&self) -> PathBuf {
        self.root.join("manifest-cache.json.sig")
    }

    pub fn staging(&self) -> PathBuf {
        self.root.join("staging")
    }

    pub fn logs(&self) -> PathBuf {
        self.root.join("logs")
    }

    pub fn log_file(&self) -> PathBuf {
        self.logs().join("companion.log")
    }

    pub fn install_log_file(&self) -> PathBuf {
        self.logs().join("install.log")
    }

    pub fn backups(&self) -> PathBuf {
        self.root.join("backups")
    }

    /// On-demand update downloads. Nothing is extracted or installed from here.
    pub fn downloads(&self) -> PathBuf {
        self.root.join("downloads")
    }

    pub fn originals_dir(&self) -> PathBuf {
        self.backups().join("originals")
    }

    pub fn backup_dir(&self, platform: Platform) -> PathBuf {
        self.backups().join(platform.key())
    }

    /// Backups are named by the SHA-256 of the file they hold.
    pub fn backup_file(&self, platform: Platform, sha256: &str) -> PathBuf {
        self.backup_dir(platform).join(format!("{sha256}.bundle"))
    }

    pub fn ensure(&self) -> Result<()> {
        for dir in [
            self.root.clone(),
            self.logs(),
            self.staging(),
            self.backups(),
            self.originals_dir(),
        ] {
            std::fs::create_dir_all(&dir).ctx(|| format!("Could not create {}", dir.display()))?;
        }
        Ok(())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn platform_folder_names_match_spec() {
        assert_eq!(AppDirs::folder_name(Platform::Win), "FEA-27 Installer");
        assert_eq!(AppDirs::folder_name(Platform::Linux), "fea-27-companion");
        assert_eq!(AppDirs::folder_name(Platform::Mac), "FEA-27 Companion");
    }
}
