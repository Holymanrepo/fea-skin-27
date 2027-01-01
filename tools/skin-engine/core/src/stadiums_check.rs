//! Read-only inspector for the separate ~1.65 GiB FEA-27 Stadiums graphics pack.
//! Never embeds, copies, or mutates `graphics/FEA-Stadiums`.

use std::fs;
use std::path::{Path, PathBuf};

use serde::Serialize;

use crate::Platform;

#[derive(Clone, Copy, Debug, PartialEq, Eq, Serialize)]
#[serde(rename_all = "camelCase")]
pub enum StadiumPackKind {
    Ready,
    CustomReady,
    MissingConfig,
    NestedFolder,
    NotInstalled,
}

#[derive(Clone, Debug, Serialize)]
#[serde(rename_all = "camelCase")]
pub struct StadiumPackStatus {
    pub kind: StadiumPackKind,
    pub path: PathBuf,
    pub expected_path: PathBuf,
    pub exists: bool,
    pub has_config_xml: bool,
    pub config_bytes: u64,
    pub image_count: usize,
    pub nested_path: Option<PathBuf>,
}

pub fn expected_stadiums_dir(platform: Platform, user_dir: Option<&Path>) -> PathBuf {
    if let Some(ud) = user_dir {
        return ud.join("graphics").join("FEA-Stadiums");
    }
    match platform {
        Platform::Win => dirs::document_dir()
            .or_else(|| dirs::home_dir().map(|h| h.join("Documents")))
            .unwrap_or_else(|| PathBuf::from("."))
            .join("Sports Interactive")
            .join("Football Manager 27")
            .join("graphics")
            .join("FEA-Stadiums"),
        Platform::Linux => dirs::home_dir()
            .unwrap_or_else(|| PathBuf::from("."))
            .join(".local/share/Sports Interactive/Football Manager 27/graphics/FEA-Stadiums"),
        Platform::Mac => dirs::home_dir()
            .unwrap_or_else(|| PathBuf::from("."))
            .join("Library/Application Support/Sports Interactive/Football Manager 27/graphics/FEA-Stadiums"),
    }
}

pub fn inspect_stadium_pack(
    platform: Platform,
    user_dir: Option<&Path>,
    custom_dir: Option<&Path>,
) -> StadiumPackStatus {
    let expected_path = expected_stadiums_dir(platform, user_dir);
    let target = custom_dir.map(Path::to_path_buf).unwrap_or_else(|| expected_path.clone());

    if !target.is_dir() {
        return StadiumPackStatus {
            kind: StadiumPackKind::NotInstalled,
            path: target,
            expected_path,
            exists: false,
            has_config_xml: false,
            config_bytes: 0,
            image_count: 0,
            nested_path: None,
        };
    }

    let config_path = target.join("config.xml");
    let config_meta = fs::metadata(&config_path).ok();
    let has_config_xml = config_meta.as_ref().is_some_and(|m| m.is_file());
    let config_bytes = config_meta.map(|m| m.len()).unwrap_or(0);

    let mut image_count = 0usize;
    if let Ok(entries) = fs::read_dir(&target) {
        for entry in entries.flatten() {
            let p = entry.path();
            if p.is_file() {
                if let Some(ext) = p.extension().and_then(|e| e.to_str()) {
                    if matches!(ext.to_ascii_lowercase().as_str(), "jpg" | "jpeg" | "png") {
                        image_count += 1;
                    }
                }
            }
        }
    }

    let mut nested_path = None;
    for candidate in [
        target.join("FEA-Stadiums").join("config.xml"),
        target.join("graphics").join("FEA-Stadiums").join("config.xml"),
    ] {
        if candidate.is_file() {
            nested_path = candidate.parent().map(Path::to_path_buf);
            break;
        }
    }

    let kind = if nested_path.is_some() && !has_config_xml {
        StadiumPackKind::NestedFolder
    } else if has_config_xml && image_count >= 1000 {
        StadiumPackKind::Ready
    } else if has_config_xml && image_count > 0 {
        StadiumPackKind::CustomReady
    } else if image_count > 0 {
        StadiumPackKind::MissingConfig
    } else {
        StadiumPackKind::NotInstalled
    };

    StadiumPackStatus {
        kind,
        path: target,
        expected_path,
        exists: true,
        has_config_xml,
        config_bytes,
        image_count,
        nested_path,
    }
}
