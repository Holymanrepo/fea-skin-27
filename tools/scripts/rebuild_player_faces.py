#!/usr/bin/env python3
"""Rebuild a Football Manager player face pack into a separate folder.

The tool never modifies the source pack. It scans UIDs from ``--src-faces``,
normalises every face to a 4:5 portrait canvas (configurable), optionally
overlays a country flag, and writes a fresh ``config.xml`` plus a Markdown
report into the output folder.

Examples
--------
Pilot run (20 faces, dry run first)::

    python scripts/rebuild_player_faces.py \
        --src-faces "D:\\...\\DF11 Classic - Megapack FM27 (15GB)" \
        --config-template "D:\\...\\df11_2027.00_complete\\player\\config.xml" \
        --out-dir "D:\\...\\df11_2027.00_complete\\player_rebuilt" \
        --dry-run --limit 20

Real pilot run::

    python scripts/rebuild_player_faces.py ... --limit 20

Full run, skipping already produced files, paletted PNG::

    python scripts/rebuild_player_faces.py ... --skip-existing \
        --format png --png-palette --png-colors 256
"""

from __future__ import annotations

import argparse
import io
import json
import os
import re
import sys
import time
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

try:
    from PIL import Image, ImageColor, ImageOps
except ImportError:  # pragma: no cover
    sys.exit("Pillow gerekli: python -m pip install Pillow")

IMAGE_EXTS = (".png", ".webp", ".jpg", ".jpeg")
EXT_PRIORITY = {".png": 0, ".webp": 1, ".jpg": 2, ".jpeg": 3}

RECORD_RE = re.compile(r'^\s*<record\s+from="([^"]*)"\s+to="([^"]*)"\s*/>\s*$')
PERSON_TARGET_RE = re.compile(r"^graphics/pictures/person/([^/]+)/portrait$")
ANY_RECORD_RE = re.compile(r"<record\s+[^>]*>")

CONFIG_HEADER = """<record>
\t<!-- resource manager options -->
\t<!-- don't preload anything in this folder -->
\t<boolean id="preload" value="false"/>
\t<!-- turn off auto mapping -->
\t<boolean id="amap" value="false"/>
\t<!-- picture mappings -->
\t<list id="maps">"""

CONFIG_FOOTER = "\t</list>\n</record>\n"


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def parse_size(value: str) -> tuple[int, int]:
    m = re.fullmatch(r"(\d+)x(\d+)", value.strip().lower())
    if not m:
        raise argparse.ArgumentTypeError("boyut WxH biçiminde olmalı, ör. 400x500")
    w, h = int(m.group(1)), int(m.group(2))
    if w < 1 or h < 1:
        raise argparse.ArgumentTypeError("boyut pozitif olmalı")
    return w, h


def parse_color(value: str) -> tuple[int, int, int, int]:
    try:
        rgb = ImageColor.getrgb(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(f"geçersiz renk: {value}") from exc
    return (*rgb[:3], 255) if len(rgb) == 3 else rgb  # type: ignore[return-value]


def human_size(num: int | float) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(num) < 1024 or unit == "TB":
            return f"{num:.1f} {unit}" if unit != "B" else f"{int(num)} B"
        num /= 1024
    return f"{num:.1f} TB"


# ---------------------------------------------------------------------------
# template
# ---------------------------------------------------------------------------

@dataclass
class MalformedRecord:
    line_no: int
    raw: str
    from_value: str
    to_value: str
    reason: str


@dataclass
class TemplateInfo:
    path: Path | None = None
    total: int = 0
    valid: dict[int, str] = field(default_factory=dict)  # uid -> line
    malformed: list[MalformedRecord] = field(default_factory=list)
    duplicates: list[tuple[int, int]] = field(default_factory=list)  # (line, uid)
    unparsable: list[tuple[int, str]] = field(default_factory=list)


def load_template(path: Path) -> TemplateInfo:
    info = TemplateInfo(path=path)
    lines = path.read_text(encoding="utf-8-sig", errors="replace").splitlines()
    for line_no, line in enumerate(lines, 1):
        if not ANY_RECORD_RE.search(line):
            continue
        info.total += 1
        m = RECORD_RE.match(line)
        if not m:
            info.unparsable.append((line_no, line.strip()))
            continue
        from_value, to_value = m.group(1).strip(), m.group(2).strip()
        target = PERSON_TARGET_RE.match(to_value)
        if not from_value.isdigit():
            reason = "from değeri tam sayı değil"
        elif not target:
            reason = "hedef graphics/pictures/person/<id>/portrait kalıbına uymuyor"
        elif target.group(1) != from_value:
            reason = f"from ({from_value}) ile hedef ID ({target.group(1)}) uyuşmuyor"
        else:
            uid = int(from_value)
            if uid in info.valid:
                info.duplicates.append((line_no, uid))
            else:
                info.valid[uid] = line
            continue
        info.malformed.append(MalformedRecord(line_no, line.strip(), from_value, to_value, reason))
    return info


# ---------------------------------------------------------------------------
# flag map
# ---------------------------------------------------------------------------

def load_flag_map(path: Path) -> dict[int, str]:
    text = path.read_text(encoding="utf-8-sig", errors="replace")
    if path.suffix.lower() == ".json":
        data = json.loads(text)
        if not isinstance(data, dict):
            raise ValueError("uid_to_flag JSON'u bir nesne olmalı: {\"<uid>\": \"<bayrak>\"}")
        return {int(k): str(v) for k, v in data.items()}
    mapping: dict[int, str] = {}
    for line_no, line in enumerate(text.splitlines(), 1):
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = [p.strip() for p in line.split(",") if p.strip()]
        if len(parts) != 2 or not parts[0].isdigit():
            raise ValueError(f"{path}:{line_no}: 'uid,bayrak' bekleniyordu")
        mapping[int(parts[0])] = parts[1]
    return mapping


def resolve_flag(value: str, flag_dir: Path | None) -> Path | None:
    candidate = Path(value)
    if candidate.suffix.lower() in IMAGE_EXTS and candidate.is_file():
        return candidate
    if flag_dir is not None:
        for ext in (".png", ".webp", ".jpg", ".jpeg"):
            probe = flag_dir / f"{value}{ext}"
            if probe.is_file():
                return probe
    return None


# ---------------------------------------------------------------------------
# face rendering
# ---------------------------------------------------------------------------

def scan_faces(src: Path) -> tuple[dict[int, Path], Counter]:
    """Return uid -> image path, preferring PNG over WebP over JPEG."""
    faces: dict[int, Path] = {}
    stats: Counter = Counter()
    with os.scandir(src) as entries:
        for entry in entries:
            stats["entries"] += 1
            try:
                if not entry.is_file():
                    continue
            except OSError:
                stats["unreadable"] += 1
                continue
            ext = os.path.splitext(entry.name)[1].lower()
            if ext not in EXT_PRIORITY:
                stats["non_image"] += 1
                continue
            stem = os.path.splitext(entry.name)[0]
            if not stem.isdigit():
                stats["invalid_name"] += 1
                continue
            uid = int(stem)
            current = faces.get(uid)
            if current is not None:
                stats["duplicate_uid"] += 1
                if EXT_PRIORITY[ext] >= EXT_PRIORITY[current.suffix.lower()]:
                    continue
            faces[uid] = Path(entry.path)
    stats["faces"] = len(faces)
    return faces, stats


def open_face(path: Path) -> Image.Image:
    with Image.open(path) as im:
        im = ImageOps.exif_transpose(im)
        return im.convert("RGBA")


def fit_face(im: Image.Image, size: tuple[int, int], fit: str,
             background: tuple[int, int, int, int]) -> Image.Image:
    width, height = size
    scale = (min if fit == "contain" else max)(width / im.width, height / im.height)
    new_size = (max(1, round(im.width * scale)), max(1, round(im.height * scale)))
    resized = im.resize(new_size, Image.Resampling.LANCZOS)
    canvas = Image.new("RGBA", size, background)
    if fit == "contain":
        offset = ((width - new_size[0]) // 2, (height - new_size[1]) // 2)
        canvas.alpha_composite(resized, offset)
    else:
        left = (new_size[0] - width) // 2
        top = (new_size[1] - height) // 2
        canvas.alpha_composite(resized.crop((left, top, left + width, top + height)))
    return canvas


def paste_flag(canvas: Image.Image, flag_path: Path, width_ratio: float,
               position: str, margin_ratio: float, opacity: float) -> None:
    flag = open_face(flag_path)
    flag_w = max(1, round(canvas.width * width_ratio))
    flag_h = max(1, round(flag.height * flag_w / flag.width))
    flag = flag.resize((flag_w, flag_h), Image.Resampling.LANCZOS)
    if opacity < 1.0:
        alpha = flag.getchannel("A").point(lambda a: int(a * opacity))
        flag.putalpha(alpha)
    margin = round(canvas.width * margin_ratio)
    x = margin if "left" in position else canvas.width - flag_w - margin
    y = margin if "top" in position else canvas.height - flag_h - margin
    canvas.alpha_composite(flag, (max(0, x), max(0, y)))


def encode_face(im: Image.Image, args: argparse.Namespace) -> bytes:
    buf = io.BytesIO()
    if args.format == "jpeg":
        if im.mode == "RGBA":
            flat = Image.new("RGB", im.size, args.background[:3])
            flat.paste(im, mask=im.getchannel("A"))
            im = flat
        im.save(buf, "JPEG", quality=args.quality, optimize=args.optimize,
                progressive=args.progressive)
    else:
        if args.png_palette:
            im = im.convert("P", palette=Image.Palette.ADAPTIVE, colors=args.png_colors)
        elif not args.keep_alpha and im.mode == "RGBA":
            flat = Image.new("RGB", im.size, args.background[:3])
            flat.paste(im, mask=im.getchannel("A"))
            im = flat
        im.save(buf, "PNG", optimize=args.optimize)
    return buf.getvalue()


def output_name(uid: int, args: argparse.Namespace) -> str:
    return f"{uid}.{'jpg' if args.format == 'jpeg' else 'png'}"


def existing_output(out_dir: Path, uid: int) -> Path | None:
    for ext in (".jpg", ".png"):
        probe = out_dir / f"{uid}{ext}"
        if probe.is_file():
            return probe
    return None


# ---------------------------------------------------------------------------
# config / report
# ---------------------------------------------------------------------------

def write_config(out_dir: Path) -> int:
    uids: list[int] = []
    for entry in os.scandir(out_dir):
        if not entry.is_file():
            continue
        stem, ext = os.path.splitext(entry.name)
        if ext.lower() in (".jpg", ".png") and stem.isdigit():
            uids.append(int(stem))
    uids.sort()
    lines = [CONFIG_HEADER]
    lines += [f'\t\t<record from="{uid}" to="graphics/pictures/person/{uid}/portrait"/>'
              for uid in uids]
    lines.append(CONFIG_FOOTER)
    (out_dir / "config.xml").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    return len(uids)


def write_report(path: Path, data: dict, args: argparse.Namespace, template: TemplateInfo,
                 faces: dict[int, Path], scan_stats: Counter,
                 flag_stats: Counter, build_stats: Counter,
                 failures: list[tuple[int, str]], reference: dict | None,
                 estimate: dict | None) -> None:
    lines: list[str] = []
    add = lines.append
    path.parent.mkdir(parents=True, exist_ok=True)
    add("# Player face rebuild raporu\n")
    add(f"- Tarih: {time.strftime('%Y-%m-%d %H:%M:%S')}")
    add(f"- Kaynak (`--src-faces`): `{args.src_faces}`")
    add(f"- Şablon: `{template.path}`" if template.path else "- Şablon: yok")
    add(f"- Çıktı: `{args.out_dir}`")
    add(f"- Hedef: {args.size[0]}x{args.size[1]}, fit={args.fit}, format={args.format}"
        + (f", JPEG q={args.quality}, optimize={args.optimize}, progressive={args.progressive}"
           if args.format == "jpeg" else
           f", palet={args.png_palette}, renk={args.png_colors}, optimize={args.optimize},"
           f" keep_alpha={args.keep_alpha}"))
    add(f"- Mod: {'DRY-RUN' if args.dry_run else 'gerçek çalışma'}, limit={args.limit or 'yok'},"
        f" skip-existing={args.skip_existing}")
    add("")

    if reference:
        add("## Referans görsel\n")
        add(f"- Yol: `{reference['path']}`")
        add(f"- Boyut: {reference['width']}x{reference['height']} "
            f"(en-boy {reference['aspect']:.4f})")
        add(f"- Hedef en-boy: {args.size[0] / args.size[1]:.4f} "
            f"({args.size[0]}x{args.size[1]})")
        if reference["aspect_mismatch"]:
            add("- **Uyarı:** referans oranı hedef oranla %2'den fazla farklı; "
                "`--size` ile birebir oran seçilebilir.")
        add("")

    add("## Şablon temizliği\n")
    add(f"- Toplam kayıt: {template.total}")
    add(f"- Geçerli benzersiz kayıt: {len(template.valid)}")
    add(f"- Bozuk/uyuşmayan kayıt: {len(template.malformed)}")
    add(f"- Mükerrer kayıt: {len(template.duplicates)}")
    add(f"- Ayrıştırılamayan satır: {len(template.unparsable)}")
    if template.malformed:
        add("\n| Satır | from | to | Neden |")
        add("| --- | --- | --- | --- |")
        for rec in template.malformed[:200]:
            add(f"| {rec.line_no} | `{rec.from_value}` | `{rec.to_value}` | {rec.reason} |")
        if len(template.malformed) > 200:
            add(f"\n... {len(template.malformed) - 200} kayıt daha (ilk 200 gösterildi).")
    if template.duplicates:
        add("\nMükerrer `from` kayıtları (ilk kayıt tutuldu): "
            + ", ".join(f"satır {ln} (uid {uid})" for ln, uid in template.duplicates[:50]))
    if template.unparsable:
        add("\nAyrıştırılamayan satırlar: "
            + ", ".join(f"satır {ln}" for ln, _ in template.unparsable[:50]))
    if template.path:
        missing = sorted(set(template.valid) - set(faces))
        extra = len(set(faces) - set(template.valid))
        add(f"\n- Şablondaki ama kaynakta görseli olmayan UID: {len(missing)}")
        add(f"- Kaynakta olup şablonda olmayan UID: {extra}")
        if missing:
            add("- İlk eksik UID'ler: " + ", ".join(str(u) for u in missing[:20]))
    add("")

    add("## Kaynak taraması\n")
    add(f"- Taranan girdi: {scan_stats['entries']}")
    add(f"- Geçerli UID görseli: {scan_stats['faces']} (mükerrer uzantı: {scan_stats['duplicate_uid']})")
    add(f"- Geçersiz ad: {scan_stats['invalid_name']}, görsel olmayan: {scan_stats['non_image']}")
    add("")

    add("## Bayrak overlay\n")
    if flag_stats["map_provided"] == 0:
        add("- `uid_to_flag` haritası verilmedi; **bayrak katmanı atlandı**.")
    else:
        add(f"- Harita kaydı: {flag_stats['map_entries']}, çözülen: {flag_stats['resolved']},"
            f" çözülemeyen: {flag_stats['unresolved']}")
    add("")

    add("## Üretim\n")
    add(f"- Planlanan: {build_stats['planned']}")
    add(f"- Yazılan: {build_stats['written']}")
    add(f"- Atlandı (zaten var): {build_stats['skipped_existing']}")
    add(f"- Hata: {build_stats['failed']}")
    add(f"- Toplam boyut: {human_size(build_stats['bytes'])}")
    if build_stats["written"]:
        add(f"- Ortalama dosya: {human_size(build_stats['bytes'] / build_stats['written'])}")
    add(f"- config.xml kaydı: {build_stats['config_records']}")
    if failures:
        add("\n### Hatalar\n")
        for uid, err in failures[:100]:
            add(f"- `{uid}`: {err}")
        if len(failures) > 100:
            add(f"- ... {len(failures) - 100} hata daha")
    add("")

    if estimate:
        add("## Tahmini disk boyutu\n")
        add(f"- Örneklenen dosya: {estimate['samples']}, ortalama: {human_size(estimate['avg'])}")
        add(f"- Bu çalışma ({estimate['planned']} dosya): {human_size(estimate['planned_bytes'])}")
        add(f"- Tamamı ({estimate['total_eligible']} dosya): {human_size(estimate['total_bytes'])}")
        add("")

    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="FM27 oyuncu yüz paketini ayrı bir klasöre yeniden üretir.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    p.add_argument("--src-faces", type=Path, required=True,
                   help="UID görsellerini içeren kaynak klasör (salt okunur)")
    p.add_argument("--config-template", type=Path,
                   help="Şablon config.xml (ör. player/config.xml veya config_2.xml)")
    p.add_argument("--out-dir", type=Path,
                   help="Çıktı klasörü (varsayılan: şablonun iki üstündeki player_rebuilt)")
    p.add_argument("--size", type=parse_size, default=(400, 500),
                   help="Hedef çözünürlük WxH")
    p.add_argument("--fit", choices=("contain", "cover"), default="contain",
                   help="contain: tüm görsel + dolgu; cover: kırp")
    p.add_argument("--background", type=parse_color, default=(255, 255, 255, 255),
                   help="Dolgu/JPEG arka plan rengi")
    p.add_argument("--format", choices=("jpeg", "png"), default="jpeg")
    p.add_argument("--quality", type=int, default=84, help="JPEG kalitesi")
    p.add_argument("--optimize", action=argparse.BooleanOptionalAction, default=True,
                   help="JPEG/PNG optimize")
    p.add_argument("--progressive", action=argparse.BooleanOptionalAction, default=False,
                   help="Progresif JPEG")
    p.add_argument("--png-palette", action="store_true", help="Paletli PNG üret")
    p.add_argument("--png-colors", type=int, default=256, help="Paletli PNG renk sayısı")
    p.add_argument("--keep-alpha", action="store_true",
                   help="PNG çıktısında alfa kanalını koru")
    p.add_argument("--skip-existing", action="store_true",
                   help="Çıktı klasöründe aynı UID varsa atla")
    p.add_argument("--limit", type=int, help="Pilot test için en fazla N dosya")
    p.add_argument("--only-template", action="store_true",
                   help="Yalnızca şablonda geçerli olan UID'leri işle")
    p.add_argument("--uid-to-flag", type=Path,
                   help="UID->bayrak haritası (JSON nesnesi veya 'uid,bayrak' CSV)")
    p.add_argument("--flag-dir", type=Path, help="Bayrak görsellerinin klasörü")
    p.add_argument("--flag-width-ratio", type=float, default=0.18)
    p.add_argument("--flag-position",
                   choices=("top-left", "top-right", "bottom-left", "bottom-right"),
                   default="bottom-right")
    p.add_argument("--flag-margin-ratio", type=float, default=0.02)
    p.add_argument("--flag-opacity", type=float, default=1.0)
    p.add_argument("--reference", type=Path,
                   help="Referans görsel (varsayılan: şablonun yanındaki 2000280572.png)")
    p.add_argument("--dry-run", action="store_true",
                   help="Hiçbir dosya yazma; özet ve tahmini boyut ver")
    p.add_argument("--estimate-samples", type=int, default=3,
                   help="Boyut tahmini için kodlanacak örnek sayısı")
    p.add_argument("--report", type=Path, help="Rapor yolu (varsayılan: out-dir/rebuild_report.md)")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if not args.src_faces.is_dir():
        return fail(f"kaynak klasör yok: {args.src_faces}")
    if args.quality < 1 or args.quality > 100:
        return fail("--quality 1..100 aralığında olmalı")
    if args.limit is not None and args.limit < 1:
        return fail("--limit en az 1 olmalı")

    if args.config_template is not None and not args.config_template.is_file():
        return fail(f"şablon bulunamadı: {args.config_template}")
    if args.out_dir is None:
        base = args.config_template.parent.parent if args.config_template else args.src_faces.parent
        args.out_dir = base / "player_rebuilt"
    args.out_dir = args.out_dir.resolve()

    reference_path = args.reference
    if reference_path is None and args.config_template is not None:
        probe = args.config_template.parent / "2000280572.png"
        if probe.is_file():
            reference_path = probe

    reference = None
    if reference_path is not None and reference_path.is_file():
        with Image.open(reference_path) as im:
            aspect = im.width / im.height
            target = args.size[0] / args.size[1]
            reference = {
                "path": reference_path,
                "width": im.width,
                "height": im.height,
                "aspect": aspect,
                "aspect_mismatch": abs(aspect - target) / target > 0.02,
            }

    template = load_template(args.config_template) if args.config_template else TemplateInfo()
    faces, scan_stats = scan_faces(args.src_faces)
    uids = sorted(faces)
    if args.only_template and template.path:
        uids = [uid for uid in uids if uid in template.valid]

    flag_map: dict[int, str] = {}
    flag_stats: Counter = Counter()
    if args.uid_to_flag:
        flag_stats["map_provided"] = 1
        flag_map = load_flag_map(args.uid_to_flag)
        flag_stats["map_entries"] = len(flag_map)
    else:
        flag_stats["map_provided"] = 0

    planned: list[int] = []
    skipped = 0
    for uid in uids:
        if args.skip_existing and existing_output(args.out_dir, uid) is not None:
            skipped += 1
            continue
        planned.append(uid)
        if args.limit is not None and len(planned) >= args.limit:
            break

    build_stats: Counter = Counter(planned=len(planned), skipped_existing=skipped)
    failures: list[tuple[int, str]] = []

    if args.dry_run:
        sample_sizes: list[int] = []
        for uid in planned[: max(0, args.estimate_samples)]:
            try:
                im = open_face(faces[uid])
                canvas = fit_face(im, args.size, args.fit, args.background)
                sample_sizes.append(len(encode_face(canvas, args)))
            except Exception as exc:  # noqa: BLE001 - rapora taşınır
                failures.append((uid, str(exc)))
        avg = sum(sample_sizes) / len(sample_sizes) if sample_sizes else 0
        total_eligible = len(uids) - skipped
        estimate = {
            "samples": len(sample_sizes),
            "avg": avg,
            "planned": len(planned),
            "planned_bytes": int(avg * len(planned)),
            "total_eligible": total_eligible,
            "total_bytes": int(avg * total_eligible),
        }
        print("\n=== DRY RUN ===")
        print(f"kaynak UID      : {len(faces)}")
        print(f"işlenecek       : {len(planned)} (limit={args.limit or 'yok'})")
        print(f"zaten var       : {skipped}")
        print(f"ortalama dosya  : {human_size(avg)} ({len(sample_sizes)} örnek)")
        print(f"bu çalışma      : {human_size(estimate['planned_bytes'])}")
        print(f"tamamı          : {human_size(estimate['total_bytes'])} ({total_eligible} dosya)")
        print(f"bayrak overlay  : {'açık' if flag_stats['map_provided'] else 'kapalı (harita yok)'}")
        if args.report:
            write_report(args.report, {}, args, template, faces, scan_stats, flag_stats,
                         build_stats, failures, reference, estimate)
            print(f"rapor           : {args.report}")
        return 0

    args.out_dir.mkdir(parents=True, exist_ok=True)
    started = time.time()
    for index, uid in enumerate(planned, 1):
        try:
            im = open_face(faces[uid])
            canvas = fit_face(im, args.size, args.fit, args.background)
            if flag_map and uid in flag_map:
                flag_path = resolve_flag(flag_map[uid], args.flag_dir)
                if flag_path is None:
                    flag_stats["unresolved"] += 1
                else:
                    flag_stats["resolved"] += 1
                    paste_flag(canvas, flag_path, args.flag_width_ratio,
                               args.flag_position, args.flag_margin_ratio,
                               args.flag_opacity)
            data = encode_face(canvas, args)
            (args.out_dir / output_name(uid, args)).write_bytes(data)
            build_stats["written"] += 1
            build_stats["bytes"] += len(data)
        except Exception as exc:  # noqa: BLE001 - rapora taşınır
            build_stats["failed"] += 1
            failures.append((uid, str(exc)))
        if index % 500 == 0 or index == len(planned):
            elapsed = time.time() - started
            print(f"[{index}/{len(planned)}] {build_stats['written']} yazıldı, "
                  f"{build_stats['failed']} hata, {human_size(build_stats['bytes'])}, "
                  f"{elapsed:.1f}s", flush=True)

    build_stats["config_records"] = write_config(args.out_dir)
    report_path = args.report or (args.out_dir / "rebuild_report.md")
    write_report(report_path, {}, args, template, faces, scan_stats, flag_stats,
                 build_stats, failures, reference, None)
    print(f"\nçıktı : {args.out_dir}")
    print(f"config: {args.out_dir / 'config.xml'} ({build_stats['config_records']} kayıt)")
    print(f"rapor : {report_path}")
    print(f"boyut : {human_size(build_stats['bytes'])}")
    return 0


def fail(message: str) -> int:
    print(f"hata: {message}", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
