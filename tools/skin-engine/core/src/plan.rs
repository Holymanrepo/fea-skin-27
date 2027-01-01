//! Where things live and whether a skin folder is a normal install or a
//! working copy.

use std::path::{Path, PathBuf};

use crate::SKIN_FOLDER;

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum SkinStatus {
    Missing,
    Present,
    DevCopy,
}

/// The Fea skin folder inside the user's FM27 data folder.
pub fn skin_dir(user_dir: &Path) -> PathBuf {
    user_dir.join("skins").join(SKIN_FOLDER)
}

/// A git working copy is left alone by install and restore.
pub fn is_dev_copy(dir: &Path) -> bool {
    dir.join(".git").exists()
}

pub fn skin_status(user_dir: &Path) -> SkinStatus {
    let dir = skin_dir(user_dir);
    if !dir.is_dir() {
        SkinStatus::Missing
    } else if is_dev_copy(&dir) {
        SkinStatus::DevCopy
    } else {
        SkinStatus::Present
    }
}
