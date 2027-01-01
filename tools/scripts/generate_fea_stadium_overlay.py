"""Generate FEA Stadiums_User overlay config.

Preserves every existing `graphics/pictures/stadium/<id>/stadium` record,
then adds club-kit mappings from fm27-club-stadiums.tsv:
  graphics/pictures/team/<club_id>/kits/fea-stadium
  graphics/pictures/team/<club_id>/kits/feacity
Unmatched clubs use fea-tv-fallback.jpg.

Overlay stadium images are stored as `feastad_<sid>.<ext>` so their file
names never collide with the read-only vanilla `graphics/Stadium` folder.
"""
from __future__ import annotations

import os
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from xml.sax.saxutils import quoteattr

OVERLAY = Path(r"C:\Users\Emre\Documents\Sports Interactive\Football Manager 27\graphics\FEA Stadiums_User")
STADIUM_REF_DIR = OVERLAY.parent / "Stadium"
CONFIG = OVERLAY / "config.xml"
FALLBACK = "fea-tv-fallback"
FEA_PREFIX = "feastad_"
TSV = Path(__file__).resolve().parents[1] / "data" / "fm27-club-stadiums.tsv"

RECORD_RE = re.compile(r'<record\s+from="([^"]+)"\s+to="(graphics/pictures/stadium/(\d+)/stadium)"\s*/>')
# Accepts legacy `<sid>_stadium.<ext>` and the idempotent re-run form `<prefix><sid>.<ext>`.
DISK_STADIUM_RE = re.compile(r'^(?:(\d+)_stadium|' + re.escape(FEA_PREFIX) + r'(\d+))\.(jpg|jpeg|png)$', re.IGNORECASE)


def overlay_name(sid: str, ext: str) -> str:
    return f"{FEA_PREFIX}{sid}{ext}"


def rename_overlay_images() -> dict[str, str]:
    """Rename overlay stadium images in place to feastad_<sid>.<ext>."""
    renamed: dict[str, str] = {}
    for entry in sorted(OVERLAY.iterdir(), key=lambda p: p.name):
        if not entry.is_file():
            continue
        dm = DISK_STADIUM_RE.match(entry.name)
        if not dm:
            continue
        sid = dm.group(1) or dm.group(2)
        target = OVERLAY / overlay_name(sid, entry.suffix)
        renamed[sid] = target.stem
        if entry.name == target.name:
            continue
        if target.exists():
            # Target already present; leave existing files untouched.
            continue
        entry.rename(target)
    return renamed


def main() -> None:
    raw = CONFIG.read_bytes()
    if raw.startswith(b"\xef\xbb\xbf"):
        raw = raw[3:]
    text = raw.decode("utf-8")

    stadium_records: list[tuple[str, str, str]] = []
    id_to_file: dict[str, str] = {}
    for m in RECORD_RE.finditer(text):
        _frm, to, sid = m.group(1), m.group(2), m.group(3)
        # Stadium from= values always use the isolated feastad_<sid> stem.
        stem = f"{FEA_PREFIX}{sid}"
        stadium_records.append((stem, to, sid))
        id_to_file.setdefault(sid, stem)

    # Rename any <sid>_stadium.<ext> files on disk to feastad_<sid>.<ext>.
    disk_stems = rename_overlay_images()

    # Include newly synced stadium files whose sid is not yet in the config.
    disk_added: list[tuple[str, str, str]] = []
    for sid, stem in sorted(disk_stems.items(), key=lambda kv: int(kv[0])):
        if sid not in id_to_file:
            id_to_file[sid] = stem
            disk_added.append((stem, f"graphics/pictures/stadium/{sid}/stadium", sid))
    disk_added.sort(key=lambda r: int(r[2]))
    stadium_records.extend(disk_added)

    if len(stadium_records) < 14288:
        raise SystemExit(f"Expected >= 14288 preserved stadium records, found {len(stadium_records)}")

    rows: list[tuple[str, str]] = []
    for line in TSV.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        parts = line.split("\t")
        if len(parts) < 2 or not parts[0].strip().isdigit() or not parts[1].strip().isdigit():
            raise SystemExit(f"Bad TSV row: {line!r}")
        rows.append((parts[0].strip(), parts[1].strip()))

    if not (OVERLAY / (FALLBACK + ".jpg")).is_file():
        raise SystemExit(f"Missing fallback image: {OVERLAY / (FALLBACK + '.jpg')}")

    lines: list[str] = [
        "<record>",
        '\t<boolean id="preload" value="false"/>',
        '\t<boolean id="amap" value="false"/>',
        "\t<list id=\"maps\">",
    ]
    for frm, to, _sid in stadium_records:
        lines.append(f"\t\t<record from={quoteattr(frm)} to={quoteattr(to)}/>")

    lines.append(f"\t\t<!-- FEA club kit mappings from fm27-club-stadiums.tsv; fallback={FALLBACK} -->")
    mapped = fallback = 0
    for club_id, stadium_id in rows:
        frm = id_to_file.get(stadium_id)
        if frm is None:
            frm = FALLBACK
            fallback += 1
        else:
            mapped += 1
        lines.append(
            f"\t\t<record from={quoteattr(frm)} to={quoteattr(f'graphics/pictures/team/{club_id}/kits/fea-stadium')}/>"
        )
        lines.append(
            f"\t\t<record from={quoteattr(frm)} to={quoteattr(f'graphics/pictures/team/{club_id}/kits/feacity')}/>"
        )

    lines += ["\t</list>", "</record>", ""]
    data = "\n".join(lines)
    tmp = OVERLAY / "config.xml.tmp"
    tmp.write_bytes(data.encode("utf-8"))
    os.replace(tmp, CONFIG)

    root = ET.parse(CONFIG).getroot()
    total = sum(1 for r in root.iter("record") if r.get("from") and r.get("to"))
    preserved_after = sum(
        1 for r in root.iter("record") if (r.get("to") or "").startswith("graphics/pictures/stadium/")
    )

    # Final verification: overlay image stems must not overlap graphics\Stadium stems.
    overlap_with_stadium_dir = 0
    if STADIUM_REF_DIR.is_dir():
        stadium_stems = {p.stem.lower() for p in STADIUM_REF_DIR.iterdir() if p.is_file()}
        overlay_stems = {
            p.stem.lower()
            for p in OVERLAY.iterdir()
            if p.is_file() and p.suffix.lower() in (".jpg", ".jpeg", ".png")
        }
        overlap_with_stadium_dir = len(stadium_stems & overlay_stems)

    print(f"PRESERVED_STADIUM={preserved_after}")
    print(f"CLUB_ROWS={len(rows)} MAPPED={mapped} FALLBACK={fallback}")
    print(f"TOTAL_RECORDS={total}")
    print(f"BOM={CONFIG.read_bytes().startswith(b'\xef\xbb\xbf')}")
    print(f"overlap_with_Stadium_dir={overlap_with_stadium_dir}")
    if overlap_with_stadium_dir != 0:
        raise SystemExit(f"Overlay file stems overlap with {STADIUM_REF_DIR}: {overlap_with_stadium_dir}")


if __name__ == "__main__":
    main()
