//! Deploy manifest reader.
//!
//! The manifest lists the folders a skin installs into. Values may contain
//! `{{gameRoot}}` and `{{userDataRoot}}` placeholders, resolved at deploy time.

use std::fs;
use std::path::{Path, PathBuf};

use serde::Deserialize;

use crate::error::{Error, IoContext, Result};

#[derive(Clone, Debug, Default, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct DeployManifest {
    #[serde(default)]
    pub schema_version: u32,
    #[serde(default)]
    pub game_root: Option<String>,
    #[serde(default)]
    pub user_data_root: Option<String>,
    #[serde(default)]
    pub backup_root: Option<String>,
    #[serde(default)]
    pub targets: Vec<DeployTarget>,
}

#[derive(Clone, Debug, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct DeployTarget {
    pub id: String,
    pub source: String,
    pub target: String,
    #[serde(default)]
    pub mode: Option<String>,
    #[serde(default)]
    pub added_by_skin: bool,
}

impl DeployManifest {
    pub fn load(path: &Path) -> Result<Self> {
        let bytes = fs::read(path).ctx(|| format!("Could not read {}", path.display()))?;
        serde_json::from_slice(&bytes)
            .map_err(|error| Error::Manifest(format!("{}: {error}", path.display())))
    }

    /// Replaces `{{gameRoot}}` and `{{userDataRoot}}` in a manifest value.
    pub fn resolve(&self, value: &str, game_root: &Path, user_root: &Path) -> String {
        value
            .replace("{{gameRoot}}", &game_root.to_string_lossy())
            .replace("{{userDataRoot}}", &user_root.to_string_lossy())
    }

    pub fn target(&self, id: &str) -> Option<&DeployTarget> {
        self.targets.iter().find(|target| target.id == id)
    }

    /// Absolute source path of a target, relative to the project folder.
    pub fn target_source(&self, id: &str, project_root: &Path) -> Option<PathBuf> {
        self.target(id).map(|target| project_root.join(&target.source))
    }
}
