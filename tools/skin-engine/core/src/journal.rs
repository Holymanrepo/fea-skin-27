//! Crash-safe record of bundle rewrites.
//!
//! The journal is written before a bundle is replaced and cleared after the
//! state file is saved. If the process dies in between, the next run still
//! knows which backup belongs to which bundle.

use std::fs;

use serde::{Deserialize, Serialize};

use crate::error::Result;
use crate::paths::AppDirs;
use crate::util;

#[derive(Clone, Debug, Default, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct Journal {
    #[serde(default)]
    pub bundles: Vec<BundleJournal>,
}

#[derive(Clone, Debug, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct BundleJournal {
    /// Bundle file name inside the game's bundle folder.
    pub bundle: String,
    /// SHA-256 of the clean file before the patch.
    pub original_sha256: String,
    /// SHA-256 of the file the patch wrote, when it finished.
    #[serde(default, skip_serializing_if = "Option::is_none")]
    pub patched_sha256: Option<String>,
    /// Backup file that holds the original bytes.
    pub backup_path: String,
}

impl Journal {
    pub fn load(dirs: &AppDirs) -> Self {
        fs::read(dirs.journal_file())
            .ok()
            .and_then(|bytes| serde_json::from_slice(&bytes).ok())
            .unwrap_or_default()
    }

    pub fn save(&self, dirs: &AppDirs) -> Result<()> {
        let bytes = serde_json::to_vec_pretty(self).expect("journal serialises");
        util::write_atomic(&dirs.journal_file(), &bytes)
    }

    pub fn is_empty(&self) -> bool {
        self.bundles.is_empty()
    }

    pub fn record(&mut self, entry: BundleJournal) {
        self.bundles.retain(|item| item.bundle != entry.bundle);
        self.bundles.push(entry);
    }

    pub fn mark_patched(&mut self, bundle: &str, patched_sha256: &str) {
        if let Some(item) = self.bundles.iter_mut().find(|item| item.bundle == bundle) {
            item.patched_sha256 = Some(patched_sha256.to_string());
        }
    }

    pub fn clear_bundle(&mut self, bundle: &str) {
        self.bundles.retain(|item| item.bundle != bundle);
    }

    pub fn clear(&mut self) {
        self.bundles.clear();
    }
}
