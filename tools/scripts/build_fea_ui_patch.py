"""
Clean-Room Fea 2.0 UI Enhancements Builder (Schema 2)
==========================================================
Reads ONLY vanilla FM27 VTAs from `D:\\FM27 YEDEK` and generates a compact,
zero-SI-copyright multi-object binary delta (`patches/fea-quick-advance.json`)
for `ui-visualtreeassets_assets_gameworldvisualtreeassetpreload.bundle`:

  1. SecondaryNavigationBar (pid=4643068090026484269)
     Left-side Quick Advance bar: `7D` | `30D` | localized `NEXT FIXTURE` (TID 12071)
     using child Label / SIText (zero blank labels, zero `{string#1}` placeholders)
     and FM27 native ReturnNextWeek / ReturnNextMonth / ReturnNextMatch + GoOnHolidayEvent.

  2. TacticalPlannerCollapsablePitchesSingle (pid=-4411574370150944845)
     Adds session-persistent `fea_pitch_idx` (Int|0..5) and 5 chained native SIStyleSetters
     (`fea-pitch-1` .. `fea-pitch-5`) wrapping `collapse-switch` (index 0 = FM Default).

  3. TacticalPlannerTeamShapePitchHeader (pid=-3533848660192749266)
     Adds `fea_pitch_idx` to BindingExpect and inserts a cyclic 6-state BindableSwitchElement
     (`fea-pitch-switch`: FM -> 1/5 -> 2/5 -> 3/5 -> 4/5 -> 5/5 -> FM) in RHS right before
     the collapse («) button.
"""
from __future__ import annotations

import argparse
import base64
import copy
import hashlib
import json
import struct
from pathlib import Path

import UnityPy
from UnityPy.helpers import TypeTreeHelper as _tth


def _patch_unitypy_null_ref_writer() -> None:
    """Fix UnityPy TypeTreeHelper.write_value missing `if ref_type_nodes is None: continue` for rid == -2."""
    orig_write = _tth.write_value

    def patched_write(value, node, writer, config):
        if node.m_Type == "ReferencedObject":
            align = _tth.metaflag_is_aligned(node.m_MetaFlag)
            for child in node.m_Children:
                if child.m_Type == "ReferencedObjectData":
                    ref_type_nodes = _tth.get_ref_type_node(value, config.assetsfile)
                    if ref_type_nodes is None:
                        continue
                    patched_write(value[child.m_Name], ref_type_nodes, writer, config)
                else:
                    patched_write(value[child.m_Name], child, writer, config)
            if align:
                writer.align_stream()
            return
        return orig_write(value, node, writer, config)

    _tth.write_value = patched_write


_patch_unitypy_null_ref_writer()

VANILLA_BUNDLE = Path(
    r"D:\FM27 YEDEK\YEDEK KLASÖRÜ\StandaloneWindows64\ui-visualtreeassets_assets_gameworldvisualtreeassetpreload.bundle"
)
VANILLA_TILES_BUNDLE = Path(
    r"D:\FM27 YEDEK\YEDEK KLASÖRÜ\StandaloneWindows64\ui-tileslayouts_assets_all.bundle"
)
VANILLA_GLOBAL_BUNDLE = Path(
    r"D:\FM27 YEDEK\YEDEK KLASÖRÜ\StandaloneWindows64\ui-visualtreeassets_assets_globalvisualtreeassetpreload.bundle"
)
VANILLA_MATCH_BUNDLE = Path(
    r"D:\FM27 YEDEK\YEDEK KLASÖRÜ\StandaloneWindows64\ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle"
)
VANILLA_INTRO_BUNDLE = Path(
    r"D:\FM27 YEDEK\YEDEK KLASÖRÜ\StandaloneWindows64\ui-visualtreeassets_assets_introvisualtreeassetpreload.bundle"
)
REPO_ROOT = Path(__file__).resolve().parents[2]
DELTA_OUT = REPO_ROOT / "src" / "patches" / "fea-ui-patch.json"
BUNDLE_NAME = "ui-visualtreeassets_assets_gameworldvisualtreeassetpreload.bundle"
TILES_BUNDLE_NAME = "ui-tileslayouts_assets_all.bundle"
GLOBAL_BUNDLE_NAME = "ui-visualtreeassets_assets_globalvisualtreeassetpreload.bundle"
MATCH_BUNDLE_NAME = "ui-visualtreeassets_assets_matchvisualtreeassetpreload.bundle"
INTRO_BUNDLE_NAME = "ui-visualtreeassets_assets_introvisualtreeassetpreload.bundle"

# Only the three Fea systems are kept in the published delta:
# pitch switcher, tactics player faces and the quick advance bar.
ALLOWED_ASSETS = {
    BUNDLE_NAME: {
        "SecondaryNavigationBar",
        "TacticalPlannerCollapsablePitchesSingle",
        "TacticalPlannerTeamShapePitchHeader",
        "PortalAdaptiveContentBlock",
        "TacticsPositionCombined",
        "TacticsPositionDetailed",
        "ClubHistoryHonoursBlock",
        "ClubHistoryHonourCardRow",
        "ClubSiteBlock",
        "ClubFacilitiesStadiumBlock",
        "FormationPositionFilled",
        "MatchTacticsPositionFilledMedium",
        "SquadOverviewPlayerBlock",
        "SquadOverviewPlayerBlockSmall",
        "PlayerKitNameCell",
        "PlayerKitShoutNameCell",
        "PlayerReportHeader",
        "PlayerAttributesLargeBlock",
    },
    GLOBAL_BUNDLE_NAME: {
        "CalendarFixtureCard_MaxRes",
        "CalendarFixtureCard_MinRes",
        "ClubSiteHeaderTemplate",
        "TacticsMatchPositionFilled",
        "TacticsPastMatchPositionFilled",
        "TeamFormationSubsRow",
        "report-player-banner-max",
        "AttributesTableTemplate",
        "LoadingScreen",
    },
    INTRO_BUNDLE_NAME: {
        "MainMenu",
    },
    MATCH_BUNDLE_NAME: {
        "GoalScoredPopup",
        "Scoreboard",
        "OverviewHeader",
    },
    TILES_BUNDLE_NAME: {
        "Portal-Medium",
        "Portal-Small",
        "CalendarToolFixturesGridComposition-Large",
        "CalendarToolFixturesGridComposition-Standard",
        "CalendarToolFixturesGridComposition-Small",
        "MainMenuHasSaveComposition-Large",
        "MainMenuHasSaveCompositionWithStore-Large-FMC",
        "MainMenuNewGameComposition-Large",
        "MainMenuNewGameCompositionWithStore-Large-FMC",
    },
}

PID_SECNAV = 4643068090026484269
PID_PITCH_SINGLE = -4411574370150944845
PID_PITCH_HEADER = -3533848660192749266
PID_PORTAL_ADAPTIVE = 1519143939276111167
PID_TACTICS_POS_COMBINED = 3127595210179668386
PID_TACTICS_POS_DETAILED = -8273082868742719783
PID_POS_IND_DETAILS = 1476694543497088899
PID_CLUB_HONOURS_BLOCK = -8436403980044243281
PID_CLUB_HONOUR_ROW = -5495443699739417454
PID_CLUB_SITE_BLOCK = -8334206648415311334
PID_CLUB_FAC_STADIUM = 842729329978726613
# Match Screen Formation IP / OOP position cell (PossessionBlock -> FMTacticsPanel -> 4189fdcb33a971b4ba2a03eb2950663b)
PID_FORMATION_POS_FILLED = 5057499412891393253
# Match Screen Formation IP / OOP compact tile (PitchTile_4x4 -> FMTacticsPanel -> 7f82d698022c2b7469658ef40eb7d580)
PID_MATCH_TACTICS_POS_MED = 5602875201237359596
# Read-only donor with a plain PersonPicture template instance (gameworld bundle).
PID_GW_PERSON_PICTURE_DONOR = -8119025413813427041

# Read-only vanilla template donor PIDs inside gameworld bundle
PID_DONOR_FOOT = -5437431291110402161
PID_DONOR_SUIT_BAR = 1776223582980073139
PID_DONOR_UPCOMING = -6419161800390734164
PID_DONOR_FILLED_LG = 3459218861556982842
PID_DONOR_WRAPPED = 9032326404595434021
PID_DONOR_KIT_DETAILS = -4402957385971461269
PID_DONOR_CLUB_PROFILE = -5435545104543764580
PID_DONOR_CLUB_LEGENDS = 6717610186323036700
PID_DONOR_YOUTH_ENV = 915184838860902977
PID_DONOR_TACTICAL_STYLES_DETAILS = -1217884259909609987
PID_TACTICAL_PLANNER_TEAM_SHAPE = -581305534822610402

PID_PORTAL_LARGE = 4144768012324290304
PID_PORTAL_MEDIUM = 4841405723422986869
PID_PORTAL_SMALL = -7158910139791183268

PID_CAL_FIX_LARGE = 4311903997157031830
PID_CAL_FIX_STANDARD = 2354905441855563899
PID_CAL_FIX_SMALL = 2289734037671929422
# Main menu composition (Large breakpoint): card order / layout (clean 2-column flow).
PID_MM_HAS_SAVE_LARGE = 669358685701627184
PID_MM_HAS_SAVE_STORE_LARGE_FMC = -4035136679471458931
PID_MM_NEW_GAME_LARGE = 3338691165124512277
PID_MM_NEW_GAME_STORE_LARGE_FMC = 6525521189729448632

PID_CAL_CARD_MAX = 38384231140656066
PID_CAL_CARD_MIN = -2061930755644103522
PID_CLUB_SITE_HEADER = 7993983355030775632
PID_GLOBAL_TEMPLATES = -9211596620732837621
# Main menu / loading brand overlays (global VTA bundle).
PID_INTRO_PANEL_BACKGROUND = -8815420355089013248
PID_LOADING_SCREEN = -3550539904855561089
# Start screen shell (intro VTA bundle): its BindingRoot (#intro-panel) hosts
# the FEA brand overlay right before the game-center prompt layer.
PID_MAIN_MENU = 8707632902888456980
# In-match tactics position cell (global VTA bundle): hosts the shirt and the
# player name, so a face can be added next to them.
PID_MATCH_POS_FILLED = 2040735658139592085
# Past-match / halftime / post-match IP & OOP tactics position cell (global VTA bundle).
PID_PAST_MATCH_POS_FILLED = 919276422481836312
# Substitutes bench row (global VTA bundle): holds the 2D FMTacticsShirt and a
# BindingRemapper that already maps `person` -> `row.person`.
PID_TEAM_FORM_SUBS_ROW = 2584811033485076174
# Match bundle: bottom squad overview strip; hosts the floating match board.
PID_SQUAD_OVERVIEW = 4934403862489788947
# Match bundle: GoalScoredPopup lower-third card (Clean White portrait + season meta).
PID_GOAL_SCORED_POPUP = 8771154169562691169
# Touchline squad strip cells (gameworld bundle): both show the 2D shirt and
# expose `person` -> `playerinfo.person`.
PID_SQUAD_OVERVIEW_PLAYER_BLOCK = 8153607655464179241
PID_SQUAD_OVERVIEW_PLAYER_BLOCK_SMALL = 8221223922909989977
# Team Talk / touchline shout name cells (gameworld bundle): hide the kit icon
# and add a PersonPicture face bound to `matchplayer.Person`.
PID_PLAYER_KIT_NAME_CELL = 6142720967692813199
PID_PLAYER_KIT_SHOUT_NAME_CELL = 6518712978760578357
# Donor in the same bundle that already contains a PersonPicture template.
PID_MATCH_FACE_DONOR = -8481717631244027132

# WTS-Skin Player Profile (4 Marked Components)
WTS_PATCH_DIR = Path(
    r"D:\FM27 YEDEK\SKINS\fm27 new skin\WTS-Skin-Windows-v1.0.0-Installer-Stadium-Pack\WTS-Skin-v1.0\files\payload\patches\27.2.1"
)
PID_PLAYER_REPORT_HEADER = 5775949770471550939
PID_PLAYER_ATTRS_LARGE = 7199728689344018492
PID_REPORT_PLAYER_BANNER_MAX = -4194025542157271532
PID_ATTRIBUTES_TABLE_TEMPLATE = -1414409681073904618


def _lz4_decode_raw(b: bytes, n: int) -> bytes:
    out = bytearray(n)
    p = 0
    q = 0
    bl = len(b)
    while p < bl:
        tok = b[p]
        p += 1
        lit = tok >> 4
        if lit == 15:
            while True:
                x = b[p]
                p += 1
                lit += x
                if x != 255:
                    break
        out[q : q + lit] = b[p : p + lit]
        p += lit
        q += lit
        if p == bl:
            break
        dist = b[p] | (b[p + 1] << 8)
        p += 2
        mlen = tok & 15
        if mlen == 15:
            while True:
                x = b[p]
                p += 1
                mlen += x
                if x != 255:
                    break
        mlen += 4
        for _ in range(mlen):
            out[q] = out[q - dist]
            q += 1
    assert q == n, f"LZ4 decoded {q} != {n}"
    return bytes(out)


def _expand_unityfs(raw: bytes) -> bytes:
    pos = 0

    def z() -> str:
        nonlocal pos
        e = raw.index(0, pos)
        s = raw[pos:e].decode("utf-8")
        pos = e + 1
        return s

    def u32() -> int:
        nonlocal pos
        v = struct.unpack(">I", raw[pos : pos + 4])[0]
        pos += 4
        return v

    def u64() -> int:
        nonlocal pos
        v = struct.unpack(">Q", raw[pos : pos + 8])[0]
        pos += 8
        return v

    assert z() == "UnityFS"
    u32()
    z()
    z()
    assert u64() == len(raw)
    c = u32()
    u = u32()
    f = u32()
    pos = (pos + 15) & ~15
    hdr_end = pos
    end = bool(f & 128)
    pos = len(raw) - c if end else pos
    cbytes = raw[pos : pos + c]
    pos += c
    info = cbytes if (f & 63) == 0 else _lz4_decode_raw(cbytes, u)
    ip = 16
    cnt = struct.unpack(">I", info[ip : ip + 4])[0]
    ip += 4
    blocks = [struct.unpack(">IIH", info[ip + i * 10 : ip + (i + 1) * 10]) for i in range(cnt)]
    pos = hdr_end if end else pos
    if f & 512:
        pos = (pos + 15) & ~15
    out = bytearray(raw)
    for us, cs, fl in blocks:
        cb = raw[pos : pos + cs]
        pos += cs
        out.extend(cb if (fl & 63) == 0 else _lz4_decode_raw(cb, us))
    return bytes(out)


def _apply_fmp1(orig_bytes: bytes, patch_bytes: bytes) -> bytes:
    basis = _expand_unityfs(orig_bytes)
    assert patch_bytes[:4] == b"FMP1"
    size = struct.unpack("<I", patch_bytes[4:8])[0]
    p = 8
    out = bytearray()
    while len(out) < size:
        op = patch_bytes[p]
        p += 1
        if op == 0:
            at, ln = struct.unpack("<II", patch_bytes[p : p + 8])
            p += 8
            out.extend(basis[at : at + ln])
        elif op == 1:
            ln = struct.unpack("<I", patch_bytes[p : p + 4])[0]
            p += 4
            out.extend(patch_bytes[p : p + ln])
            p += ln
        else:
            raise ValueError(f"Unknown FMP1 op: {op}")
    return bytes(out)


def load_wts_vta_trees(vanilla_bundle: Path, bundle_name: str, pids: tuple[int, ...]) -> dict[int, dict]:
    fmp_path = WTS_PATCH_DIR / f"{bundle_name}.fmp"
    if not fmp_path.is_file():
        raise SystemExit(f"WTS FMP1 patch not found: {fmp_path}")
    mod_bytes = _apply_fmp1(vanilla_bundle.read_bytes(), fmp_path.read_bytes())
    env_w = UnityPy.load(mod_bytes)
    out = {}
    for obj in env_w.objects:
        if obj.type.name == "MonoBehaviour" and obj.path_id in pids:
            out[obj.path_id] = obj.read_typetree()
    for pid in pids:
        assert pid in out, f"WTS VTA {pid} missing in {bundle_name}.fmp"
    return out


def strip_unwanted_player_attrs_blocks(tree: dict) -> dict:
    """Keep Box 4 (Info + AttributeSpiderChartExpanded) while stripping unmarked Tactical/Form blocks."""
    t = copy.deepcopy(tree)
    refs = {r["rid"]: r for r in t["references"]["RefIds"]}
    root_rid = t["m_VisualTree"]["rid"]
    comp_rid = refs[root_rid]["data"]["m_Children"][0]["rid"]
    drop_names = {"fm27-wts-bundle-tactical", "fm27-wts-bundle-form"}
    drop_aliases = {"ScoutedTacticalEffectiveness", "PlayerFormMatchRatingsBlock"}
    kept_children = []
    for ch in refs[comp_rid]["data"]["m_Children"]:
        cd = refs[ch["rid"]]["data"]
        sd = refs.get(cd.get("m_SerializedData", {}).get("rid"), {}).get("data", {})
        nm = sd.get("name", "") if isinstance(sd, dict) else ""
        alias = cd.get("m_TemplateAlias", "")
        if nm in drop_names or alias in drop_aliases:
            continue
        kept_children.append(ch)
    refs[comp_rid]["data"]["m_Children"] = kept_children

    def _collect_nested_rids(obj, out_list: list[int]) -> None:
        if isinstance(obj, dict):
            if "rid" in obj and isinstance(obj["rid"], int):
                out_list.append(obj["rid"])
            for v in obj.values():
                _collect_nested_rids(v, out_list)
        elif isinstance(obj, list):
            for v in obj:
                _collect_nested_rids(v, out_list)

    reachable: set[int] = {-2}
    stack = [root_rid]
    while stack:
        rid = stack.pop()
        if rid in reachable or rid not in refs:
            continue
        reachable.add(rid)
        nested: list[int] = []
        _collect_nested_rids(refs[rid].get("data", {}), nested)
        for nrid in nested:
            if nrid not in reachable and nrid in refs:
                stack.append(nrid)

    assert 1014 in reachable and 1015 in reachable and 1016 in reachable, (
        f"ComponentElement bindings lost! 1014={1014 in reachable}, 1015={1015 in reachable}, 1016={1016 in reachable}"
    )
    t["references"]["RefIds"] = [r for r in t["references"]["RefIds"] if r["rid"] in reachable]

    used_aliases = {
        r["data"].get("m_TemplateAlias")
        for r in t["references"]["RefIds"]
        if isinstance(r.get("data"), dict) and r["data"].get("m_TemplateAlias")
    }
    t["m_Usings"] = [u for u in t.get("m_Usings", []) if u.get("alias") in used_aliases]
    return t


def enhance_wts_player_report_header_vta(tree: dict) -> dict:
    """Bake WTS root modifier classes onto PlayerReportHeader without needing a BepInEx runtime."""
    t = copy.deepcopy(tree)
    refs = {r["rid"]: r for r in t["references"]["RefIds"]}
    r1001 = refs[1001]["data"]
    cls1001 = list(r1001.get("m_Classes", []))
    for mod_cls in (
        "wts-portrait-fixed",
        "wts-header-rows-fixed",
        "wts-header-height-fixed",
        "wts-grade-surface-fixed",
        "wts-grade-tint-uss",
        "fm27-selective-scouting-gate",
    ):
        if mod_cls not in cls1001:
            cls1001.append(mod_cls)
    r1001["m_Classes"] = cls1001

    if 1264 in refs:
        d1264 = refs[1264].get("data", {})
        if isinstance(d1264, dict) and "m_Classes" in d1264:
            c1264 = list(d1264.get("m_Classes", []))
            if "wtss-player-profile-ui-large" not in c1264:
                c1264.append("wtss-player-profile-ui-large")
            d1264["m_Classes"] = c1264
    return t


def enhance_wts_player_banner_vta(tree: dict) -> dict:
    """Bake native Apps: binding and native Shirt Back Surname SIText into report-player-banner-max."""
    t = copy.deepcopy(tree)
    ref_list = t["references"]["RefIds"]
    refs = {r["rid"]: r for r in ref_list}

    # Find #fm27-wts-quick-goals-value as a verified SI.Bindable.SIText donor
    goals_el_r = None
    apps_el_r = None
    person_name_el_r = None
    for r in ref_list:
        d = r.get("data", {})
        if not isinstance(d, dict) or d.get("m_FullTypeName") != "SI.Bindable.SIText":
            continue
        sd_rid = d.get("m_SerializedData", {}).get("rid")
        sd = refs.get(sd_rid, {}).get("data", {}) if sd_rid in refs else {}
        if isinstance(sd, dict):
            if sd.get("name") == "fm27-wts-quick-goals-value":
                goals_el_r = r
            tb = sd.get("TextBinding", {})
            if isinstance(tb, dict) and tb.get("m_kind") == 1:
                if tb.get("m_direct", {}).get("Path", {}).get("m_path") == "person.Name":
                    person_name_el_r = r

    for r in ref_list:
        d = r.get("data", {})
        if not isinstance(d, dict) or "m_SerializedData" not in d:
            continue
        sd_rid = d.get("m_SerializedData", {}).get("rid")
        sd = refs.get(sd_rid, {}).get("data", {}) if sd_rid in refs else {}
        if isinstance(sd, dict) and sd.get("name") == "fm27-wts-quick-apps-value":
            apps_el_r = r
            break

    assert goals_el_r is not None and apps_el_r is not None, "Missing goals/apps donor in report-player-banner-max"
    assert person_name_el_r is not None, "Missing person.Name SIText donor in report-player-banner-max"

    # A) Convert #fm27-wts-quick-apps-value Label -> bound SI.Bindable.SIText (StartingAppearances)
    goals_sd_r = refs[goals_el_r["data"]["m_SerializedData"]["rid"]]
    apps_sd_rid = apps_el_r["data"]["m_SerializedData"]["rid"]
    apps_old_id = apps_el_r["data"]["m_Id"]
    apps_parent = copy.deepcopy(apps_el_r["data"]["m_Parent"])
    apps_old_uxml_id = refs[apps_sd_rid]["data"].get("uxmlAssetId", apps_old_id)

    apps_el_r["type"] = copy.deepcopy(goals_el_r["type"])
    apps_el_r["data"] = copy.deepcopy(goals_el_r["data"])
    apps_el_r["data"]["m_Id"] = apps_old_id
    apps_el_r["data"]["m_Parent"] = apps_parent
    apps_el_r["data"]["m_Classes"] = ["body-md", "wtss-player-header__value", "fm27-wts-quick-apps-value"]
    apps_el_r["data"]["m_SerializedData"] = {"rid": apps_sd_rid}

    new_apps_sd = copy.deepcopy(goals_sd_r)
    new_apps_sd["rid"] = apps_sd_rid
    new_apps_sd["data"]["uxmlAssetId"] = apps_old_uxml_id
    new_apps_sd["data"]["name"] = "fm27-wts-quick-apps-value"
    new_apps_sd["data"]["TextBinding"]["m_direct"]["Path"]["m_path"] = "person.SeasonStatsCombinedRow.StartingAppearances"
    for idx, item in enumerate(ref_list):
        if item["rid"] == apps_sd_rid:
            ref_list[idx] = new_apps_sd
            break

    # B) Inject SI.Bindable.SIText (person.Surname) into the 3 shirt-name hosts
    next_rid = max(r["rid"] for r in ref_list) + 1
    next_uid = 710291000
    name_sd_r = refs[person_name_el_r["data"]["m_SerializedData"]["rid"]]
    host_classes = (
        "fm27-lab-header-shirt-name-host-200020",
        "fm27-lab-header-shirt-name-host-200022",
        "fm27-lab-header-shirt-name-host-200036",
    )
    injected_hosts = 0
    for r in list(ref_list):
        d = r.get("data", {})
        if not isinstance(d, dict):
            continue
        cls = d.get("m_Classes", [])
        if any(hc in cls for hc in host_classes) and not d.get("m_Children"):
            el_rid = next_rid
            sd_rid = next_rid + 1
            next_rid += 2
            uid = next_uid
            next_uid += 1

            el_copy = copy.deepcopy(person_name_el_r)
            el_copy["rid"] = el_rid
            el_copy["data"]["m_Id"] = uid
            el_copy["data"]["m_Parent"] = {"rid": r["rid"]}
            el_copy["data"]["m_Children"] = []
            el_copy["data"]["m_RuleIndex"] = -1
            el_copy["data"]["m_Classes"] = ["fm27-shirt-player-name"]
            el_copy["data"]["m_SerializedData"] = {"rid": sd_rid}

            sd_copy = copy.deepcopy(name_sd_r)
            sd_copy["rid"] = sd_rid
            sd_copy["data"]["uxmlAssetId"] = uid
            sd_copy["data"]["name"] = "ShirtPlayerSurname"
            sd_copy["data"]["name_UxmlAttributeFlags"] = 1
            sd_copy["data"]["pickingMode"] = 1
            sd_copy["data"]["pickingMode_UxmlAttributeFlags"] = 1
            sd_copy["data"]["TextBinding"]["m_kind"] = 1
            sd_copy["data"]["TextBinding"]["m_direct"]["Path"]["m_path"] = "person.Surname"

            ref_list.extend([el_copy, sd_copy])
            d["m_Children"] = [{"rid": el_rid}]
            injected_hosts += 1

    assert injected_hosts == 3, f"Expected 3 shirt-name hosts, injected {injected_hosts}"
    return t

# 22 Club Broadcast TV Channel Bugs (exact FM27 Club UniqueIds)
TV_CHANNEL_CLUBS: list[tuple[str, int]] = [
    ("fenerbahce", 1870),
    ("galatasaray", 1871),
    ("besiktas", 1866),
    ("bursaspor", 1867),
    ("real-madrid", 1736),
    ("barcelona", 1708),
    ("man-utd", 680),
    ("liverpool", 676),
    ("chelsea", 630),
    ("arsenal", 602),
    ("juventus", 1139),
    ("ac-milan", 1099),
    ("inter", 1135),
    ("benfica", 1487),
    ("porto", 1478),
    ("sporting-cp", 1489),
    ("celtic", 1569),
    ("rangers", 1570),
    ("lyon", 865),
    ("bayern", 915),
    ("al-ahly", 106756),
    ("zamalek", 106755),
]


def _binding_path_block(path: str) -> bytes:
    raw = path.encode("ascii")
    assert len(raw) < 255
    return struct.pack("<I", 3 + len(raw)) + bytes([1, 1, len(raw)]) + raw


def build_set_datastore_event(src_path: str, dst_path: str) -> list[int]:
    """Single SetDatastoreValueEvent (d9 0f e1 57): src_path -> dst_path."""
    ev = (
        bytes([0xD9, 0x0F, 0xE1, 0x57, 0x01])
        + _binding_path_block(src_path)
        + _binding_path_block(dst_path)
        + bytes([0x00, 0x00])
    )
    return list(bytes([1, 1, 1, 1, 1]) + struct.pack("<I", len(ev)) + ev)


def build_quick_holiday_events(const_name: str) -> list[int]:
    """
    Native FM27 2-step event stream:
      1) SetDatastoreValueEvent (d9 0f e1 57): <const_name> -> holiday.ReturnDateType
      2) GoOnHolidayEvent       (01 21 7b 2d): holiday (ReturnFromHoliday = false)
    """
    ev1 = (
        bytes([0xD9, 0x0F, 0xE1, 0x57, 0x01])
        + _binding_path_block(const_name)
        + _binding_path_block("holiday.ReturnDateType")
        + bytes([0x00, 0x00])
    )
    ev2 = (
        bytes([0x01, 0x21, 0x7B, 0x2D, 0x01])
        + _binding_path_block("holiday")
        + bytes([0x00])
    )
    stream = (
        bytes([1, 1, 1, 2])
        + bytes([1]) + struct.pack("<I", len(ev1)) + ev1
        + bytes([1]) + struct.pack("<I", len(ev2)) + ev2
    )
    return list(stream)


def build_translation_arg_bytes(game_id: int, fallback: str) -> list[int]:
    """SI.Translation.TranslationID VisualArg payload for SIText.TextBinding."""
    type_str = b"SI.VisualScripting.GenericVisualArg`1[SI.Translation.TranslationID]"
    fb = fallback.encode("ascii")
    arg_body = bytes([len(type_str)]) + type_str + struct.pack("<I", game_id) + bytes([1, len(fb)]) + fb
    return list(bytes([1]) + struct.pack("<I", len(arg_body)) + arg_body)


def build_bool_cond_setter_args(src_path: str, dst_path: str, cond_bool_path: str) -> list[int]:
    """
    Build VisualArg stream for BindingSetter bool-conditioned copy (GUID 5116d1eea3b6b50438201e93682cd198):
      1) BindingPath(src_path)
      2) BindingPath(dst_path)
      3) Boolean(false)
      4) StructList<BooleanArg>([ (cond_bool_path, invert=false) ])
      5) Enum LogicOperator = 0 (AND)
    """
    def pack_arg(type_name: bytes, payload: bytes) -> bytes:
        body = bytes([len(type_name)]) + type_name + payload
        return struct.pack("<I", len(body)) + body

    src_b = src_path.encode("ascii")
    dst_b = dst_path.encode("ascii")
    cond_b = cond_bool_path.encode("ascii")

    a1 = pack_arg(
        b"SI.VisualScripting.GenericVisualArg`1[SI.Bindable.BindingPath]",
        bytes([1, len(src_b)]) + src_b,
    )
    a2 = pack_arg(
        b"SI.VisualScripting.GenericVisualArg`1[SI.Bindable.BindingPath]",
        bytes([1, len(dst_b)]) + dst_b,
    )
    a3 = pack_arg(b"SI.VisualScripting.BooleanVisualArg", bytes([0]))
    a4 = pack_arg(
        b"SI.VisualScripting.StructListVisualArg`1[SI.Bindable.BooleanArg]",
        bytes([1, 1, len(cond_b)]) + cond_b + bytes([0]),
    )
    a5 = pack_arg(
        b"SI.VisualScripting.EnumVisualArg`1[SI.VisualScripting.VisibleFunctions+LogicOperator]",
        struct.pack("<I", 0),
    )
    return list(bytes([5]) + a1 + a2 + a3 + a4 + a5)


def build_dyn_kit_image_args(
    object_data_path: str, resource_type: int, kit_type: str, use_default: bool = False
) -> list[int]:
    """
    Build VisualArg stream for DynamicReferenceToAddressableID (GUID 6579775e848422d42a8a5ab277ded932):
      1) BindingPath(object_data_path)
      2) Enum FM.Graphics.GraphicsUtils+ResourceType (6 = Kit2D -> graphics/pictures/team/<id>/kits/<kit_type>)
      3) String(kit_type)
      4) Boolean(use_default)
    """
    def pack_arg(type_name: bytes, payload: bytes) -> bytes:
        body = bytes([len(type_name)]) + type_name + payload
        return struct.pack("<I", len(body)) + body

    od_b = object_data_path.encode("ascii")
    kt_b = kit_type.encode("ascii")
    a1 = pack_arg(
        b"SI.VisualScripting.GenericVisualArg`1[SI.Bindable.BindingPath]",
        bytes([1, len(od_b)]) + od_b,
    )
    a2 = pack_arg(
        b"SI.VisualScripting.EnumVisualArg`1[FM.Graphics.GraphicsUtils+ResourceType]",
        struct.pack("<I", resource_type),
    )
    a3 = pack_arg(b"SI.VisualScripting.StringVisualArg", bytes([1, len(kt_b)]) + kt_b)
    a4 = pack_arg(b"SI.VisualScripting.BooleanVisualArg", bytes([1 if use_default else 0]))
    return list(bytes([4]) + a1 + a2 + a3 + a4)


def build_dyn_crest_image_args(binding_path: str, table_type: int = 3) -> list[int]:
    """VisualArg stream for a club crest / database-table image:
      1) BindingKeyVisualArg(0)
      2) Enum FM.UI.DatabaseTableType (3 = club)
      3) BindingPath(binding_path)
    Byte layout taken from the vanilla AboutClubTile binding (same GUID)."""
    def pack_arg(type_name: bytes, payload: bytes) -> bytes:
        body = bytes([len(type_name)]) + type_name + payload
        return struct.pack("<I", len(body)) + body

    bp = binding_path.encode("ascii")
    a1 = pack_arg(b"SI.Bindable.BindingKeyVisualArg", bytes([0]))
    a2 = pack_arg(
        b"SI.VisualScripting.EnumVisualArg`1[FM.UI.DatabaseTableType]",
        struct.pack("<I", table_type),
    )
    a3 = pack_arg(
        b"SI.VisualScripting.GenericVisualArg`1[SI.Bindable.BindingPath]",
        bytes([1, len(bp)]) + bp,
    )
    return list(bytes([3]) + a1 + a2 + a3)


def build_int_eq_style_args(binding_path: str, eq_val: int, true_class: str, false_class: str = "") -> list[int]:
    """
    Build VisualArg stream for BindIntComparisonToAOrBUssClass (GUID 140747f179a528b4b9e2447e9eb7122f):
      1) BindingPath(binding_path)
      2) Enum ComparisonOperator = 2 (Equals)
      3) Int32(eq_val)
      4) String(true_class)
      5) String(false_class)
      6) Bool(true)
      7) Bool(true)
    """
    def pack_arg(type_name: bytes, payload: bytes) -> bytes:
        body = bytes([len(type_name)]) + type_name + payload
        return struct.pack("<I", len(body)) + body

    bp_bytes = binding_path.encode("ascii")
    tc_bytes = true_class.encode("ascii")
    fc_bytes = false_class.encode("ascii")

    a1 = pack_arg(
        b"SI.VisualScripting.GenericVisualArg`1[SI.Bindable.BindingPath]",
        bytes([1, len(bp_bytes)]) + bp_bytes,
    )
    a2 = pack_arg(
        b"SI.VisualScripting.EnumVisualArg`1[SI.VisualScripting.GeneralVisualFunction+ComparisonOperator]",
        struct.pack("<I", 2),  # Equals
    )
    a3 = pack_arg(b"SI.VisualScripting.Int32VisualArg", struct.pack("<i", eq_val))
    a4 = pack_arg(b"SI.VisualScripting.StringVisualArg", bytes([1, len(tc_bytes)]) + tc_bytes)
    a5 = pack_arg(b"SI.VisualScripting.StringVisualArg", bytes([1, len(fc_bytes)]) + fc_bytes)
    a6 = pack_arg(b"SI.VisualScripting.BooleanVisualArg", bytes([1]))
    a7 = pack_arg(b"SI.VisualScripting.BooleanVisualArg", bytes([1]))
    return list(bytes([7]) + a1 + a2 + a3 + a4 + a5 + a6 + a7)


def build_condition_progress_args(binding_path: str) -> list[int]:
    """
    Build 7-arg VisualArg stream for SIProgressBar (GUID 63f4210baba97a94ca3a7a4985e77e1a):
      1) BindingKeyVisualArg(0)
      2) AssetReferenceVisualArg(256d604ac1ad51a4eaf752c77ba39ef6 -> RawConditionDataCollection)
      3) StringVisualArg("IconSmallStyle")
      4) SingleVisualArg(0.0)
      5) SingleVisualArg(100.0)
      6) BooleanVisualArg(false)
      7) BindingPath(binding_path)
    """
    def pack_arg(type_name: bytes, payload: bytes) -> bytes:
        body = bytes([len(type_name)]) + type_name + payload
        return struct.pack("<I", len(body)) + body

    bp = binding_path.encode("ascii")
    guid = b"256d604ac1ad51a4eaf752c77ba39ef6"
    col = b"IconSmallStyle"
    a1 = pack_arg(b"SI.Bindable.BindingKeyVisualArg", bytes([0]))
    a2 = pack_arg(b"SI.VisualScripting.AssetReferenceVisualArg", bytes([len(guid)]) + guid + bytes([1, 0, 1, 0]))
    a3 = pack_arg(b"SI.VisualScripting.StringVisualArg", bytes([1, len(col)]) + col)
    a4 = pack_arg(b"SI.VisualScripting.SingleVisualArg", struct.pack("<f", 0.0))
    a5 = pack_arg(b"SI.VisualScripting.SingleVisualArg", struct.pack("<f", 100.0))
    a6 = pack_arg(b"SI.VisualScripting.BooleanVisualArg", bytes([0]))
    a7 = pack_arg(b"SI.VisualScripting.GenericVisualArg`1[SI.Bindable.BindingPath]", bytes([1, len(bp)]) + bp)
    return list(bytes([7]) + a1 + a2 + a3 + a4 + a5 + a6 + a7)


def build_comp_trophy_image_args(comp_prefix: str = "row.Competition", slot: str = "trophy") -> list[int]:
    """
    Build 6-arg VisualArg stream for FM27 Competition Badge / Trophy SIImage
    (GUID 7a35874b5cb0acb4d846df3f46c3a872):
      1) BindingPath("<comp_prefix>.ObjectLookupData")
      2) BindingPath("<comp_prefix>.PrimaryColor")
      3) BindingPath("<comp_prefix>.SecondaryColor")
      4) BindingPath("<comp_prefix>.TertiaryColor")
      5) Enum FM.Graphics.GraphicsUtils+ResourceType = 1 (Logo)
      6) StringVisualArg(slot -> "trophy" resolves graphics/pictures/comp/trophy<id>/logo)
    """
    def pack_arg(type_name: bytes, payload: bytes) -> bytes:
        body = bytes([len(type_name)]) + type_name + payload
        return struct.pack("<I", len(body)) + body

    bp_type = b"SI.VisualScripting.GenericVisualArg`1[SI.Bindable.BindingPath]"
    args = []
    for field in ("ObjectLookupData", "PrimaryColor", "SecondaryColor", "TertiaryColor"):
        b = f"{comp_prefix}.{field}".encode("ascii")
        args.append(pack_arg(bp_type, bytes([1, len(b)]) + b))
    args.append(
        pack_arg(
            b"SI.VisualScripting.EnumVisualArg`1[FM.Graphics.GraphicsUtils+ResourceType]",
            struct.pack("<I", 1),
        )
    )
    sb = slot.encode("ascii")
    args.append(pack_arg(b"SI.VisualScripting.StringVisualArg", bytes([1, len(sb)]) + sb))
    return list(bytes([6]) + b"".join(args))


def build_int_range_style_args(binding_path: str, collection_guid: str, column_name: str) -> list[int]:
    """
    Build 3-arg VisualArg stream for SIStyleSetter (GUID e930251618f03ce409af91c288df22bb):
      1) BindingPath(binding_path)
      2) AssetReferenceVisualArg(collection_guid -> e.g. FootednessDataCollection 106526b643a418c4c8e20bbdcd5ca56d)
      3) StringVisualArg(column_name -> e.g. "XXLLeftImage" / "XXLRightImage")
    Attaches strength-strong / strength-weak / strength-unused USS class dynamically.
    """
    def pack_arg(type_name: bytes, payload: bytes) -> bytes:
        body = bytes([len(type_name)]) + type_name + payload
        return struct.pack("<I", len(body)) + body

    bp = binding_path.encode("ascii")
    guid = collection_guid.encode("ascii")
    col = column_name.encode("ascii")
    a1 = pack_arg(b"SI.VisualScripting.GenericVisualArg`1[SI.Bindable.BindingPath]", bytes([1, len(bp)]) + bp)
    a2 = pack_arg(b"SI.VisualScripting.AssetReferenceVisualArg", bytes([len(guid)]) + guid + bytes([1, 0, 1, 0]))
    a3 = pack_arg(b"SI.VisualScripting.StringVisualArg", bytes([1, len(col)]) + col)
    return list(bytes([3]) + a1 + a2 + a3)


def make_ve_asset(
    rid: int,
    parent_rid: int,
    elem_id: int,
    full_type: str,
    classes: list[str],
    data_rid: int,
    children: list[int],
) -> dict:
    return {
        "rid": rid,
        "type": {
            "class": "VisualElementAsset",
            "ns": "UnityEngine.UIElements",
            "asm": "UnityEngine.UIElementsModule",
        },
        "data": {
            "m_FullTypeName": full_type,
            "m_XmlNamespace": {"prefix": "", "resolvedNamespace": ""},
            "m_Id": elem_id,
            "m_Parent": {"rid": parent_rid},
            "m_Children": [{"rid": c} for c in children],
            "m_VisualTreeAsset": {"m_FileID": 0, "m_PathID": 0},
            "m_NamespaceDefinitions": [],
            "m_Properties": [],
            "m_RuleIndex": -1,
            "m_Classes": classes,
            "m_StylesheetPaths": [],
            "m_Stylesheets": [],
            "m_SerializedData": {"rid": data_rid},
            "m_SkipClone": 0,
        },
    }


def make_delta(orig: bytes, patched: bytes) -> list[dict]:
    """O(N) exact binary delta using 32-byte anchors."""
    ops: list[dict] = []
    i = 0
    j = 0
    n_orig = len(orig)
    n_pat = len(patched)

    def emit_copy(off: int, length: int) -> None:
        if length <= 0:
            return
        if ops and ops[-1]["op"] == "copy" and ops[-1]["offset"] + ops[-1]["len"] == off:
            ops[-1]["len"] += length
        else:
            ops.append({"op": "copy", "offset": off, "len": length})

    def emit_insert(chunk: bytes) -> None:
        if not chunk:
            return
        if ops and ops[-1]["op"] == "insert":
            prev = base64.b64decode(ops[-1]["data"])
            ops[-1]["data"] = base64.b64encode(prev + chunk).decode("ascii")
        else:
            ops.append({"op": "insert", "data": base64.b64encode(chunk).decode("ascii")})

    ANCHOR = 32
    while j < n_pat:
        if i < n_orig and orig[i] == patched[j]:
            start_i = i
            while i < n_orig and j < n_pat and orig[i] == patched[j]:
                i += 1
                j += 1
            emit_copy(start_i, i - start_i)
            continue

        found = False
        for look in range(0, min(512, n_pat - j - ANCHOR + 1)):
            needle = patched[j + look : j + look + ANCHOR]
            pos = orig.find(needle, i)
            if pos != -1 and pos - i < 512:
                emit_insert(patched[j : j + look])
                i = pos
                j += look
                found = True
                break
        if not found:
            emit_insert(patched[j:])
            break
    return ops


def apply_delta(orig: bytes, ops: list[dict]) -> bytes:
    out = bytearray()
    for step in ops:
        if step["op"] == "copy":
            off = step["offset"]
            out.extend(orig[off : off + step["len"]])
        elif step["op"] == "insert":
            out.extend(base64.b64decode(step["data"]))
        else:
            raise ValueError(f"Unknown op: {step['op']}")
    return bytes(out)


def validate_vta_refids(tree: dict, label: str) -> dict:
    """Statik VTA dogrulamasi: references.RefIds artan rid sirasinda,
    mukerrersiz ve m_VisualElementAssets / m_TemplateAssets / m_Children
    tarafindan basvurulan her rid'i eksiksiz iceriyor mu?

    Serilestirilmis bir VTA'da tum elementler references.RefIds altinda tek bir
    duz listede durur; VisualElementAsset ve TemplateAsset girdileri
    data.m_Children (ayrica data.m_Parent / data.m_SerializedData) ile birbirine
    rid referansi verir. Bu fonksiyon o referans grafigini dogrular ve hata
    durumunda SystemExit firlatir.
    """
    refs = (tree.get("references") or {}).get("RefIds") or []
    if not refs:
        raise SystemExit(f"{label}: references.RefIds bos")
    rids = [r.get("rid") for r in refs]
    if any(rid is None for rid in rids):
        raise SystemExit(f"{label}: rid alani olmayan RefIds girdisi var")
    if rids != sorted(rids):
        raise SystemExit(f"{label}: RefIds artan rid sirasinda degil")
    counts: dict[int, int] = {}
    for rid in rids:
        counts[rid] = counts.get(rid, 0) + 1
    duplicates = sorted(rid for rid, n in counts.items() if n > 1)
    if duplicates:
        raise SystemExit(f"{label}: mukerrer rid(ler): {duplicates}")

    known = set(rids)
    class_counts: dict[str, int] = {}
    referenced: set[int] = set()
    for entry in refs:
        cls = (entry.get("type") or {}).get("class") or ""
        if cls in ("VisualElementAsset", "TemplateAsset"):
            class_counts[cls] = class_counts.get(cls, 0) + 1
        data = entry.get("data") or {}
        for child in data.get("m_Children") or []:
            if isinstance(child, dict) and "rid" in child:
                referenced.add(child["rid"])
        parent = data.get("m_Parent")
        if isinstance(parent, dict) and "rid" in parent:
            referenced.add(parent["rid"])
        serialized = data.get("m_SerializedData")
        if isinstance(serialized, dict) and "rid" in serialized:
            referenced.add(serialized["rid"])

    missing = sorted(rid for rid in referenced if rid not in known and rid != -2)
    if missing:
        raise SystemExit(f"{label}: RefIds eksik rid(ler): {missing}")
    return {
        "refs": len(rids),
        "visual_element_assets": class_counts.get("VisualElementAsset", 0),
        "template_assets": class_counts.get("TemplateAsset", 0),
        "referenced": len(referenced),
    }


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build the Fea Skin VTA delta (fea-ui-patch.json)."
    )
    parser.add_argument(
        "--bundle-dir",
        default=r"D:\FM27 YEDEK\YEDEK KLASÖRÜ\StandaloneWindows64",
        help="FM27 bundle folder (StandaloneWindows64).",
    )
    parser.add_argument(
        "--out",
        default=None,
        help="Output JSON path (default: src/patches/fea-ui-patch.json).",
    )
    return parser.parse_args()


def main() -> None:
    global VANILLA_BUNDLE, VANILLA_TILES_BUNDLE, VANILLA_GLOBAL_BUNDLE, VANILLA_MATCH_BUNDLE, VANILLA_INTRO_BUNDLE, DELTA_OUT
    args = _parse_args()
    bundle_dir = Path(args.bundle_dir)
    VANILLA_BUNDLE = bundle_dir / BUNDLE_NAME
    VANILLA_TILES_BUNDLE = bundle_dir / TILES_BUNDLE_NAME
    VANILLA_GLOBAL_BUNDLE = bundle_dir / GLOBAL_BUNDLE_NAME
    VANILLA_MATCH_BUNDLE = bundle_dir / MATCH_BUNDLE_NAME
    VANILLA_INTRO_BUNDLE = bundle_dir / INTRO_BUNDLE_NAME
    if args.out:
        DELTA_OUT = Path(args.out)
    if not VANILLA_BUNDLE.is_file():
        raise SystemExit(f"Vanilla FM27 bundle not found: {VANILLA_BUNDLE}")

    env = UnityPy.load(str(VANILLA_BUNDLE))

    # 1. Extract clean vanilla UxmlSerializedData templates
    tpl_remapper = None
    tpl_vars = None
    tpl_setter = None
    tpl_enabled = None
    tpl_button = None
    tpl_label = None
    tpl_sitext = None
    tpl_stylesetter = None
    tpl_switch = None
    tpl_siimage = None

    objs = {}
    trees = {}
    orig_raws = {}
    donor_trees = {}

    target_gw_pids = (
        PID_SECNAV,
        PID_PITCH_SINGLE,
        PID_PITCH_HEADER,
        PID_PORTAL_ADAPTIVE,
        PID_TACTICS_POS_COMBINED,
        PID_TACTICS_POS_DETAILED,
        PID_POS_IND_DETAILS,
        PID_CLUB_HONOURS_BLOCK,
        PID_CLUB_HONOUR_ROW,
        PID_CLUB_SITE_BLOCK,
        PID_CLUB_FAC_STADIUM,
        PID_FORMATION_POS_FILLED,
        PID_MATCH_TACTICS_POS_MED,
        PID_SQUAD_OVERVIEW_PLAYER_BLOCK,
        PID_SQUAD_OVERVIEW_PLAYER_BLOCK_SMALL,
        PID_PLAYER_KIT_NAME_CELL,
        PID_PLAYER_KIT_SHOUT_NAME_CELL,
        PID_PLAYER_REPORT_HEADER,
        PID_PLAYER_ATTRS_LARGE,
    )
    donor_gw_pids = (
        PID_DONOR_FOOT,
        PID_DONOR_SUIT_BAR,
        PID_DONOR_UPCOMING,
        PID_DONOR_FILLED_LG,
        PID_DONOR_WRAPPED,
        PID_GW_PERSON_PICTURE_DONOR,
        PID_DONOR_KIT_DETAILS,
        PID_DONOR_CLUB_PROFILE,
        PID_DONOR_CLUB_LEGENDS,
        PID_DONOR_YOUTH_ENV,
        PID_DONOR_TACTICAL_STYLES_DETAILS,
    )

    for obj in env.objects:
        if obj.type.name != "MonoBehaviour":
            continue
        if obj.path_id in target_gw_pids:
            objs[obj.path_id] = obj
            orig_raws[obj.path_id] = bytes(obj.get_raw_data())
            trees[obj.path_id] = obj.read_typetree()
        elif obj.path_id in donor_gw_pids:
            donor_trees[obj.path_id] = obj.read_typetree()
        raw = obj.get_raw_data()
        if (
            tpl_remapper is None
            or tpl_vars is None
            or tpl_setter is None
            or tpl_enabled is None
            or tpl_button is None
            or tpl_label is None
            or tpl_sitext is None
            or tpl_stylesetter is None
            or tpl_switch is None
            or tpl_siimage is None
        ):
            if any(
                k in raw
                for k in (
                    b"GoOnHolidayCard",
                    b"GoOnHolidayWidget",
                    b"Label/UxmlSerializedData",
                    b"TacticalPlannerCollapsablePitchesSingle",
                    b"SIImage/UxmlSerializedData",
                )
            ):
                try:
                    t = obj.read_typetree()
                except Exception:
                    continue
                t_name = t.get("m_Name", "")
                for r in t.get("references", {}).get("RefIds", []):
                    cls = r.get("type", {}).get("class", "")
                    if cls == "BindingRemapper/UxmlSerializedData" and t_name == "GoOnHolidayWidget" and tpl_remapper is None:
                        tpl_remapper = copy.deepcopy(r)
                    elif cls == "BindingVariables/UxmlSerializedData" and t_name == "GoOnHolidayWidget" and tpl_vars is None:
                        tpl_vars = copy.deepcopy(r)
                    elif cls == "BindingSetter/UxmlSerializedData" and t_name == "GoOnHolidayWidget" and tpl_setter is None:
                        tpl_setter = copy.deepcopy(r)
                    elif cls == "SIEnabled/UxmlSerializedData" and t_name == "GoOnHolidayWidget" and r.get("rid") == 1038 and tpl_enabled is None:
                        tpl_enabled = copy.deepcopy(r)
                    elif cls == "SIButton/UxmlSerializedData" and t_name == "GoOnHolidayCard" and r.get("rid") == 1012 and tpl_button is None:
                        tpl_button = copy.deepcopy(r)
                    elif cls == "Label/UxmlSerializedData" and tpl_label is None:
                        tpl_label = copy.deepcopy(r)
                    elif cls == "SIText/UxmlSerializedData" and tpl_sitext is None:
                        tpl_sitext = copy.deepcopy(r)
                    elif cls == "SIStyleSetter/UxmlSerializedData" and tpl_stylesetter is None:
                        tpl_stylesetter = copy.deepcopy(r)
                    elif cls == "BindableSwitchElement/UxmlSerializedData" and tpl_switch is None:
                        tpl_switch = copy.deepcopy(r)
                    elif cls == "SIImage/UxmlSerializedData" and tpl_siimage is None:
                        tpl_siimage = copy.deepcopy(r)

    assert len(objs) == len(target_gw_pids), f"Missing target VTAs: found {list(objs.keys())}"
    assert len(donor_trees) == len(donor_gw_pids), f"Missing donor VTAs: found {list(donor_trees.keys())}"
    assert all(
        x is not None
        for x in (
            tpl_remapper,
            tpl_vars,
            tpl_setter,
            tpl_enabled,
            tpl_button,
            tpl_label,
            tpl_sitext,
            tpl_stylesetter,
            tpl_switch,
            tpl_siimage,
        )
    )

    def make_label_pair(rid_el: int, rid_data: int, parent_rid: int, elem_id: int, text: str, classes: list[str]):
        el = make_ve_asset(rid_el, parent_rid, elem_id, "UnityEngine.UIElements.Label", classes, rid_data, [])
        data = copy.deepcopy(tpl_label)
        data["rid"] = rid_data
        d = data["data"]
        d["uxmlAssetId"] = elem_id
        d["name"] = ""
        d["name_UxmlAttributeFlags"] = 0
        d["pickingMode"] = 1  # Ignore (pass clicks to parent SIButton)
        d["pickingMode_UxmlAttributeFlags"] = 1
        d["text"] = text
        d["text_UxmlAttributeFlags"] = 1
        return el, data

    def make_sitext_tid_pair(
        rid_el: int, rid_data: int, parent_rid: int, elem_id: int, game_id: int, fallback: str, classes: list[str]
    ):
        el = make_ve_asset(rid_el, parent_rid, elem_id, "SI.Bindable.SIText", classes, rid_data, [])
        data = copy.deepcopy(tpl_sitext)
        data["rid"] = rid_data
        d = data["data"]
        d["uxmlAssetId"] = elem_id
        d["name"] = ""
        d["name_UxmlAttributeFlags"] = 0
        d["pickingMode"] = 1
        d["pickingMode_UxmlAttributeFlags"] = 1
        d["text"] = ""
        d["text_UxmlAttributeFlags"] = 0
        d["TextCase"] = 0
        d["DebugDisplay"] = fallback
        d["TextBinding"] = {
            "m_kind": 2,
            "m_direct": {"Path": {"m_path": ""}, "Nullable": 0},
            "m_visualFunction": {
                "m_target": {"m_guid": "eae2be944eee9e2449baef416111a087"},
                "m_inputs": {
                    "m_variable": {"m_argumentBytes": build_translation_arg_bytes(game_id, fallback)}
                },
                "m_outputs": {"m_variable": {"m_argumentBytes": []}},
            },
        }
        d["TextBinding_UxmlAttributeFlags"] = 1
        return el, data

    def make_clean_button(
        rid_el: int,
        rid_data: int,
        parent_rid: int,
        elem_id: int,
        name: str,
        classes: list[str],
        child_rid: int,
        events_bytes: list[int],
        hover_binding_path: str = "",
    ):
        el = make_ve_asset(rid_el, parent_rid, elem_id, "SI.Bindable.SIButton", classes, rid_data, [child_rid])
        data = copy.deepcopy(tpl_button)
        data["rid"] = rid_data
        d = data["data"]
        d["uxmlAssetId"] = elem_id
        d["name"] = name
        d["name_UxmlAttributeFlags"] = 1
        d["text"] = ""
        d["text_UxmlAttributeFlags"] = 0
        d["StaticText"] = ""
        d["StaticText_UxmlAttributeFlags"] = 0
        d["BindTextFunction"] = {
            "m_target": {"m_guid": ""},
            "m_inputs": {"m_variable": {"m_argumentBytes": []}},
            "m_outputs": {"m_variable": {"m_argumentBytes": []}},
        }
        d["BindTextFunction_UxmlAttributeFlags"] = 0
        d["Events"] = {"m_bytes": events_bytes}
        d["Events_UxmlAttributeFlags"] = 1
        d["RightClickEvents"] = {"m_bytes": []}
        d["RightClickEvents_UxmlAttributeFlags"] = 0
        if hover_binding_path:
            d["HoverBinding"] = {"m_path": hover_binding_path}
            d["HoverBinding_UxmlAttributeFlags"] = 1
            d["TriggerHoverBindingWhenFocused"] = 1
            d["TriggerHoverBindingWhenFocused_UxmlAttributeFlags"] = 1
        else:
            d["HoverBinding"] = {"m_path": ""}
            d["HoverBinding_UxmlAttributeFlags"] = 0
            d["TriggerHoverBindingWhenFocused"] = 0
            d["TriggerHoverBindingWhenFocused_UxmlAttributeFlags"] = 0
        return el, data

    # =========================================================================
    # VTA 1: SecondaryNavigationBar — Left Quick Advance Bar (7D | 30D | Next Fixture)
    #   BindingRemapper (holiday -> human.GoOnHoliday)
    #     -> BindingVariables (fea_hov_7d, fea_hov_30d, fea_hov_match)
    #       -> BindingSetter (GUID 5116d1ee... pre-sets holiday.ReturnDateType on hover!)
    #         -> SIEnabled (holiday.CanConfirm — hydrates human.GoOnHoliday!)
    #           -> [7D] [30D] [NEXT FIXTURE]
    # =========================================================================
    t_sec = trees[PID_SECNAV]
    refs = t_sec["references"]["RefIds"]
    rid = max(r["rid"] for r in refs) + 10

    r_bar_el, r_bar_data = rid, rid + 1
    r_vars_el, r_vars_data = rid + 2, rid + 3
    r_set_el, r_set_data = rid + 4, rid + 5
    r_en_el, r_en_data = rid + 6, rid + 7
    r_7d_el, r_7d_data, r_7d_lbl_el, r_7d_lbl_data = rid + 8, rid + 9, rid + 10, rid + 11
    r_30d_el, r_30d_data, r_30d_lbl_el, r_30d_lbl_data = rid + 12, rid + 13, rid + 14, rid + 15
    r_m_el, r_m_data, r_m_lbl_el, r_m_lbl_data = rid + 16, rid + 17, rid + 18, rid + 19

    row_cls = ["row-direction-normal", "align-items-center", "flex-no-shrink-class"]

    bar_el = make_ve_asset(
        r_bar_el, 1003, 710270001, "SI.Bindable.BindingRemapper",
        ["fea-qa-bar"] + row_cls,
        r_bar_data, [r_vars_el],
    )
    bar_data = copy.deepcopy(tpl_remapper)
    bar_data["rid"] = r_bar_data
    bar_data["data"]["uxmlAssetId"] = 710270001
    bar_data["data"]["name"] = "fea-qa-bar"
    bar_data["data"]["name_UxmlAttributeFlags"] = 1
    bar_data["data"]["Mappings"] = [{
        "m_serialisedType": 0,
        "from": "holiday",
        "to": {"m_path": "human.GoOnHoliday"},
        "type": {"id": 1196378226},
    }]
    bar_data["data"]["Mappings_UxmlAttributeFlags"] = 1

    vars_el = make_ve_asset(
        r_vars_el, r_bar_el, 710270005, "SI.Bindable.BindingVariables",
        row_cls, r_vars_data, [r_set_el],
    )
    vars_data = copy.deepcopy(tpl_vars)
    vars_data["rid"] = r_vars_data
    vars_data["data"]["uxmlAssetId"] = 710270005
    vars_data["data"]["name"] = "fea-qa-vars"
    vars_data["data"]["name_UxmlAttributeFlags"] = 1
    vars_data["data"]["ValueVariables"] = [
        {"m_name": "fea_hov_7d", "m_scopeValue": {"m_serializedData": "Bool|0|"}},
        {"m_name": "fea_hov_30d", "m_scopeValue": {"m_serializedData": "Bool|0|"}},
        {"m_name": "fea_hov_match", "m_scopeValue": {"m_serializedData": "Bool|0|"}},
    ]
    vars_data["data"]["ReferenceVariables"] = []
    vars_data["data"]["ValueVariables_UxmlAttributeFlags"] = 1
    vars_data["data"]["ReferenceVariables_UxmlAttributeFlags"] = 0

    set_el = make_ve_asset(
        r_set_el, r_vars_el, 710270006, "SI.Bindable.BindingSetter",
        row_cls, r_set_data, [r_en_el],
    )
    set_data = copy.deepcopy(tpl_setter)
    set_data["rid"] = r_set_data
    set_data["data"]["uxmlAssetId"] = 710270006
    set_data["data"]["name"] = "fea-qa-setter"
    set_data["data"]["name_UxmlAttributeFlags"] = 1
    set_data["data"]["ValueVariables"] = []
    set_data["data"]["ReferenceVariables"] = []
    set_data["data"]["ValueVariables_UxmlAttributeFlags"] = 0
    set_data["data"]["ReferenceVariables_UxmlAttributeFlags"] = 0
    set_data["data"]["BindFunction"] = [
        {
            "m_target": {"m_guid": "5116d1eea3b6b50438201e93682cd198"},
            "m_inputs": {
                "m_variable": {
                    "m_argumentBytes": build_bool_cond_setter_args("const.Zero", "holiday.ReturnDateType", "fea_hov_7d")
                }
            },
            "m_outputs": {"m_variable": {"m_argumentBytes": []}},
        },
        {
            "m_target": {"m_guid": "5116d1eea3b6b50438201e93682cd198"},
            "m_inputs": {
                "m_variable": {
                    "m_argumentBytes": build_bool_cond_setter_args("const.One", "holiday.ReturnDateType", "fea_hov_30d")
                }
            },
            "m_outputs": {"m_variable": {"m_argumentBytes": []}},
        },
        {
            "m_target": {"m_guid": "5116d1eea3b6b50438201e93682cd198"},
            "m_inputs": {
                "m_variable": {
                    "m_argumentBytes": build_bool_cond_setter_args("const.Two", "holiday.ReturnDateType", "fea_hov_match")
                }
            },
            "m_outputs": {"m_variable": {"m_argumentBytes": []}},
        },
    ]
    set_data["data"]["BindFunction_UxmlAttributeFlags"] = 1

    en_el = make_ve_asset(
        r_en_el, r_set_el, 710270007, "SI.Bindable.SIEnabled",
        row_cls, r_en_data, [r_7d_el, r_30d_el, r_m_el],
    )
    en_data = copy.deepcopy(tpl_enabled)
    en_data["rid"] = r_en_data
    en_data["data"]["uxmlAssetId"] = 710270007
    en_data["data"]["name"] = "fea-qa-enabled"
    en_data["data"]["name_UxmlAttributeFlags"] = 1
    en_data["data"]["InvertDirectBinding"] = 0
    en_data["data"]["InvertDirectBinding_UxmlAttributeFlags"] = 1
    en_data["data"]["IgnoreDisabledOpacity"] = 0
    en_data["data"]["Binding"] = {
        "m_kind": 1,
        "m_direct": {"Path": {"m_path": "holiday.CanConfirm"}, "Nullable": 0},
        "m_visualFunction": {
            "m_target": {"m_guid": ""},
            "m_inputs": {"m_variable": {"m_argumentBytes": []}},
            "m_outputs": {"m_variable": {"m_argumentBytes": []}},
        },
    }
    en_data["data"]["Binding_UxmlAttributeFlags"] = 1

    b7_el, b7_data = make_clean_button(
        r_7d_el, r_7d_data, r_en_el, 710270002, "fea-qa-7d", ["fea-qa-btn", "fea-qa-7d"], r_7d_lbl_el,
        build_quick_holiday_events("const.Zero"),
        hover_binding_path="fea_hov_7d",
    )
    l7_el, l7_data = make_label_pair(r_7d_lbl_el, r_7d_lbl_data, r_7d_el, 710270012, "7D", ["fea-qa-label"])

    b30_el, b30_data = make_clean_button(
        r_30d_el, r_30d_data, r_en_el, 710270003, "fea-qa-30d", ["fea-qa-btn", "fea-qa-30d"], r_30d_lbl_el,
        build_quick_holiday_events("const.One"),
        hover_binding_path="fea_hov_30d",
    )
    l30_el, l30_data = make_label_pair(r_30d_lbl_el, r_30d_lbl_data, r_30d_el, 710270013, "30D", ["fea-qa-label"])

    bm_el, bm_data = make_clean_button(
        r_m_el, r_m_data, r_en_el, 710270004, "fea-qa-match", ["fea-qa-btn", "fea-qa-match"], r_m_lbl_el,
        build_quick_holiday_events("const.Two"),
        hover_binding_path="fea_hov_match",
    )
    # Clean TranslationID 12071 ("NEXT FIXTURE" -> Turkish "SONRAKİ MAÇ", zero {string#1}!)
    lm_el, lm_data = make_sitext_tid_pair(
        r_m_lbl_el, r_m_lbl_data, r_m_el, 710270014, 12071, "NEXT FIXTURE", ["fea-qa-label"],
    )

    for r in refs:
        if r.get("rid") == 1003:
            ch = r["data"]["m_Children"]
            idx = next(i for i, c in enumerate(ch) if c["rid"] == 1014)
            ch.insert(idx + 1, {"rid": r_bar_el})
            break
    refs.extend([
        bar_el, bar_data,
        vars_el, vars_data,
        set_el, set_data,
        en_el, en_data,
        b7_el, b7_data, l7_el, l7_data,
        b30_el, b30_data, l30_el, l30_data,
        bm_el, bm_data, lm_el, lm_data,
    ])
    objs[PID_SECNAV].save_typetree(t_sec)

    # =========================================================================
    # VTA 2: TacticalPlannerCollapsablePitchesSingle — fea_pitch_idx + 5 SIStyleSetters
    # =========================================================================
    t_ps = trees[PID_PITCH_SINGLE]
    ps_refs = t_ps["references"]["RefIds"]
    ps_by_rid = {r["rid"]: r for r in ps_refs}

    # Add session-persistent fea_pitch_idx (0 = FM Default, 1..5 = 5 Fea grass turfs) to [1009] BindingVariables
    s1009_rid = ps_by_rid[1009]["data"]["m_SerializedData"]["rid"]
    ps_by_rid[s1009_rid]["data"]["ValueVariables"].append({
        "m_name": "fea_pitch_idx",
        "m_scopeValue": {"m_serializedData": "Int|0|(Session,Implicit,{fea_pitch_idx},{fea_pitch_idx})"},
    })

    # Chain 5 SIStyleSetters between [1017] and [1021] (collapse-switch)
    ps_rid = max(r["rid"] for r in ps_refs) + 10
    chain_els = []
    parent_r = 1017
    for idx_val in range(1, 6):
        el_rid = ps_rid
        dt_rid = ps_rid + 1
        ps_rid += 2
        next_child = el_rid + 2 if idx_val < 5 else 1021
        eid = 710271000 + idx_val
        s_el = make_ve_asset(
            el_rid, parent_r, eid, "SI.Bindable.SIStyleSetter", ["flex-grow-class"], dt_rid, [next_child]
        )
        s_data = copy.deepcopy(tpl_stylesetter)
        s_data["rid"] = dt_rid
        sd = s_data["data"]
        sd["uxmlAssetId"] = eid
        sd["name"] = f"fea-pitch-style-{idx_val}"
        sd["name_UxmlAttributeFlags"] = 1
        sd["BindFunction"] = {
            "m_target": {"m_guid": "140747f179a528b4b9e2447e9eb7122f"},
            "m_inputs": {
                "m_variable": {
                    "m_argumentBytes": build_int_eq_style_args("fea_pitch_idx", idx_val, f"fea-pitch-{idx_val}", "")
                }
            },
            "m_outputs": {"m_variable": {"m_argumentBytes": []}},
        }
        sd["BindFunction_UxmlAttributeFlags"] = 1
        chain_els.extend([s_el, s_data])
        if idx_val == 1:
            # Reparent [1017] -> first style setter
            ps_by_rid[1017]["data"]["m_Children"] = [{"rid": el_rid}]
        parent_r = el_rid
    # Update [1021]'s m_Parent to last style setter
    ps_by_rid[1021]["data"]["m_Parent"] = {"rid": parent_r}
    ps_refs.extend(chain_els)
    objs[PID_PITCH_SINGLE].save_typetree(t_ps)

    # =========================================================================
    # VTA 3: TacticalPlannerTeamShapePitchHeader — Cyclic Pitch Button right before «
    # =========================================================================
    t_ph = trees[PID_PITCH_HEADER]
    ph_refs = t_ph["references"]["RefIds"]
    ph_by_rid = {r["rid"]: r for r in ph_refs}

    # Add optional fea_pitch_idx parameter to [1001] BindingExpect so it inherits from Single
    s1001_rid = ph_by_rid[1001]["data"]["m_SerializedData"]["rid"]
    ph_by_rid[s1001_rid]["data"]["Parameters"].append({
        "m_serialisedType": 0,
        "name": "fea_pitch_idx",
        "type": {"id": 0},
        "isOptional": 1,
        "defaultValue": {
            "m_kind": 0,
            "Path": {"m_path": ""},
            "m_scopeValue": {"m_serializedData": ""},
        },
    })

    ph_rid = max(r["rid"] for r in ph_refs) + 10
    sw_el_rid = ph_rid
    sw_data_rid = ph_rid + 1
    ph_rid += 2

    # 6 cyclic states: 0 (FM) -> 1 (1/5) -> 2 (2/5) -> 3 (3/5) -> 4 (4/5) -> 5 (5/5) -> 0 (FM)
    STATES = [
        ("FM", "const.One", ["fea-pitch-btn"]),
        ("1/5", "const.Two", ["fea-pitch-btn", "fea-pitch-btn-active"]),
        ("2/5", "const.Three", ["fea-pitch-btn", "fea-pitch-btn-active"]),
        ("3/5", "const.Four", ["fea-pitch-btn", "fea-pitch-btn-active"]),
        ("4/5", "const.Five", ["fea-pitch-btn", "fea-pitch-btn-active"]),
        ("5/5", "const.Zero", ["fea-pitch-btn", "fea-pitch-btn-active"]),
    ]
    sw_children = []
    ph_new = []
    for idx_val, (lbl_text, next_const, btn_classes) in enumerate(STATES):
        b_el_rid, b_dt_rid = ph_rid, ph_rid + 1
        l_el_rid, l_dt_rid = ph_rid + 2, ph_rid + 3
        ph_rid += 4
        sw_children.append(b_el_rid)
        b_el, b_dt = make_clean_button(
            b_el_rid, b_dt_rid, sw_el_rid, 710272010 + idx_val, f"fea-pitch-btn-{idx_val}",
            btn_classes, l_el_rid, build_set_datastore_event(next_const, "fea_pitch_idx"),
        )
        l_el, l_dt = make_label_pair(
            l_el_rid, l_dt_rid, b_el_rid, 710272020 + idx_val, lbl_text, ["fea-pitch-btn-label"]
        )
        ph_new.extend([b_el, b_dt, l_el, l_dt])

    sw_el = make_ve_asset(
        sw_el_rid, 1005, 710272001, "SI.Bindable.BindableSwitchElement",
        ["fea-pitch-switch"], sw_data_rid, sw_children,
    )
    sw_data = copy.deepcopy(tpl_switch)
    sw_data["rid"] = sw_data_rid
    swd = sw_data["data"]
    swd["uxmlAssetId"] = 710272001
    swd["name"] = "fea-pitch-switch"
    swd["name_UxmlAttributeFlags"] = 1
    swd["AlwaysInstantiate"] = 0
    swd["VisibilityType"] = 0
    swd["BindDirectAsMask"] = 0
    swd["InvertDirectBinding"] = 0
    swd["Binding"] = {
        "m_kind": 1,
        "m_direct": {"Path": {"m_path": "fea_pitch_idx"}, "Nullable": 0},
        "m_visualFunction": {
            "m_target": {"m_guid": ""},
            "m_inputs": {"m_variable": {"m_argumentBytes": []}},
            "m_outputs": {"m_variable": {"m_argumentBytes": []}},
        },
    }
    swd["Binding_UxmlAttributeFlags"] = 1

    # Insert fea-pitch-switch into [1005] RHS right BEFORE [1010] (collapse « button)
    rhs_children = ph_by_rid[1005]["data"]["m_Children"]
    c1010_idx = next(i for i, c in enumerate(rhs_children) if c["rid"] == 1010)
    rhs_children.insert(c1010_idx, {"rid": sw_el_rid})
    ph_refs.extend([sw_el, sw_data] + ph_new)
    objs[PID_PITCH_HEADER].save_typetree(t_ph)

    # =========================================================================
    # VTA 4: PortalAdaptiveContentBlock — Clean-Room Retro FEA TV + News/Table
    # =========================================================================
    t_pa = trees[PID_PORTAL_ADAPTIVE]
    pa_refs = t_pa["references"]["RefIds"]
    pa_by_rid = {r["rid"]: r for r in pa_refs}

    # Register MatchPreviewCardHeader & CompetitionSiteFixturesTile_4x6 in m_Usings (Addressables GUIDs from vanilla)
    if not any(u.get("alias") == "MatchPreviewCardHeader" for u in t_pa["m_Usings"]):
        t_pa["m_Usings"].append({
            "alias": "MatchPreviewCardHeader",
            "path": "e5a1489ba47a2a8458e1e395882462a8",
            "asset": {"m_FileID": 0, "m_PathID": 0},
        })
    if not any(u.get("alias") == "CompetitionSiteFixturesTile_4x6" for u in t_pa["m_Usings"]):
        t_pa["m_Usings"].append({
            "alias": "CompetitionSiteFixturesTile_4x6",
            "path": "9851305a2eb81b94babe789da041ef4a",
            "asset": {"m_FileID": 0, "m_PathID": 0},
        })

    # Extract clean VisualElement/UxmlSerializedData & TemplateContainer/UxmlSerializedData from vanilla PortalAdaptiveContentBlock
    tpl_ve = copy.deepcopy(pa_by_rid[pa_by_rid[1008]["data"]["m_SerializedData"]["rid"]])
    tpl_tmpl_el = copy.deepcopy(pa_by_rid[1076])
    tpl_tmpl_data = copy.deepcopy(pa_by_rid[pa_by_rid[1076]["data"]["m_SerializedData"]["rid"]])

    # 1) Remove News ([1020]) & FixtureSchedule ([1021] EmployedOnly) from LHS ([1016]);
    #    League Fixtures (CompetitionSiteFixturesTile_4x6 bound to `comp`) will be placed in LHS below.
    pa_by_rid[1016]["data"]["m_Children"] = []
    # 2) Remove PlayerStats ([1045]) from Employed ([1032]) so LeagueTable fills bottom-right
    pa_by_rid[1032]["data"]["m_Children"] = [
        c for c in pa_by_rid[1032]["data"]["m_Children"] if c["rid"] != 1045
    ]
    # 3) Clear hardcoded 600px inline height on LeagueTable ([1065])
    pa_by_rid[1065]["data"]["m_RuleIndex"] = -1

    # 4) Turn [1008] into vertical stage (.fea-portal-stage) and tag [1014] as .fea-portal-bottom-row
    pa_by_rid[1008]["data"]["m_Classes"] = ["fea-portal-stage"]
    if "fea-portal-bottom-row" not in pa_by_rid[1014]["data"]["m_Classes"]:
        pa_by_rid[1014]["data"]["m_Classes"].append("fea-portal-bottom-row")

    def make_ve_pair(
        rid_el: int,
        rid_data: int,
        parent_rid: int,
        elem_id: int,
        name: str,
        classes: list[str],
        children: list[int],
        ignore_picking: bool = False,
    ):
        el = make_ve_asset(
            rid_el, parent_rid, elem_id, "UnityEngine.UIElements.VisualElement", classes, rid_data, children
        )
        data = copy.deepcopy(tpl_ve)
        data["rid"] = rid_data
        d = data["data"]
        d["uxmlAssetId"] = elem_id
        d["name"] = name
        d["name_UxmlAttributeFlags"] = 1 if name else 0
        d["pickingMode"] = 1 if ignore_picking else 0
        d["pickingMode_UxmlAttributeFlags"] = 1 if ignore_picking else 0
        return el, data

    pa_rid = max(r["rid"] for r in pa_refs) + 20
    pa_new: list[dict] = []

    def alloc2() -> tuple[int, int]:
        nonlocal pa_rid
        a, b = pa_rid, pa_rid + 1
        pa_rid += 2
        return a, b

    r_stage_el, r_stage_dt = alloc2()
    r_shell_el, r_shell_dt = alloc2()
    r_clip_el, r_clip_dt = alloc2()
    r_fix_remap_el, r_fix_remap_dt = alloc2()
    r_fix_sw_el, r_fix_sw_dt = alloc2()
    r_standby_el, r_standby_dt = alloc2()
    r_standby_lbl_el, r_standby_lbl_dt = alloc2()
    r_match_el, r_match_dt = alloc2()
    r_stad_remap_el, r_stad_remap_dt = alloc2()
    r_stad_img_el, r_stad_img_dt = alloc2()
    r_card_el, r_card_dt = alloc2()
    r_bug_anc_el, r_bug_anc_dt = alloc2()
    r_club_remap_el, r_club_remap_dt = alloc2()
    r_bug_logo_el, r_bug_logo_dt = alloc2()
    r_bezel_el, r_bezel_dt = alloc2()
    r_lfix_el, r_lfix_dt = alloc2()

    # Chain 22 native SIStyleSetters for club TV channel corner bugs (fea_club.UniqueId == <uid>)
    first_setter_rid = pa_rid
    setter_parent = r_club_remap_el
    setter_chain: list[dict] = []
    for idx_ch, (slug, club_uid) in enumerate(TV_CHANNEL_CLUBS):
        s_el_rid, s_dt_rid = alloc2()
        next_child_rid = pa_rid if idx_ch < len(TV_CHANNEL_CLUBS) - 1 else r_bug_logo_el
        eid = 710275100 + idx_ch
        s_el = make_ve_asset(
            s_el_rid,
            setter_parent,
            eid,
            "SI.Bindable.SIStyleSetter",
            ["fea-tv-bug-setter"],
            s_dt_rid,
            [next_child_rid],
        )
        s_dt = copy.deepcopy(tpl_stylesetter)
        s_dt["rid"] = s_dt_rid
        sd = s_dt["data"]
        sd["uxmlAssetId"] = eid
        sd["name"] = f"fea-tv-setter-{slug}"
        sd["name_UxmlAttributeFlags"] = 1
        sd["pickingMode"] = 1
        sd["pickingMode_UxmlAttributeFlags"] = 1
        sd["BindFunction"] = {
            "m_target": {"m_guid": "140747f179a528b4b9e2447e9eb7122f"},
            "m_inputs": {
                "m_variable": {
                    "m_argumentBytes": build_int_eq_style_args(
                        "fea_club.UniqueId", club_uid, f"fea-tv-ch-{slug}", ""
                    )
                }
            },
            "m_outputs": {"m_variable": {"m_argumentBytes": []}},
        }
        sd["BindFunction_UxmlAttributeFlags"] = 1
        setter_chain.extend([s_el, s_dt])
        setter_parent = s_el_rid

    # Assemble FEA TV tree
    pa_new.extend(make_ve_pair(r_stage_el, r_stage_dt, 1008, 710275001, "fea-portal-tv-stage", ["fea-portal-tv-stage"], [r_shell_el]))
    pa_new.extend(make_ve_pair(r_shell_el, r_shell_dt, r_stage_el, 710275002, "fea-tv-shell", ["fea-tv-shell"], [r_clip_el, r_bezel_el]))
    pa_new.extend(make_ve_pair(r_clip_el, r_clip_dt, r_shell_el, 710275003, "fea-tv-screen-clip", ["fea-tv-screen-clip"], [r_fix_remap_el, r_bug_anc_el]))

    # Fixture BindingRemapper (fixture -> team.NextFixture, type 1718188148)
    fr_el = make_ve_asset(
        r_fix_remap_el, r_clip_el, 710275004, "SI.Bindable.BindingRemapper", ["fea-tv-remapper"], r_fix_remap_dt, [r_fix_sw_el]
    )
    fr_dt = copy.deepcopy(tpl_remapper)
    fr_dt["rid"] = r_fix_remap_dt
    fr_dt["data"]["uxmlAssetId"] = 710275004
    fr_dt["data"]["name"] = "fea-tv-fixture-remapper"
    fr_dt["data"]["name_UxmlAttributeFlags"] = 1
    fr_dt["data"]["Mappings"] = [{
        "m_serialisedType": 0,
        "from": "fixture",
        "to": {"m_path": "team.NextFixture"},
        "type": {"id": 1718188148},
    }]
    fr_dt["data"]["Mappings_UxmlAttributeFlags"] = 1
    pa_new.extend([fr_el, fr_dt])

    # Fixture BindableSwitchElement (0 = NoFixture standby, 1 = MatchPreviewCardHeader)
    fsw_el = make_ve_asset(
        r_fix_sw_el, r_fix_remap_el, 710275005, "SI.Bindable.BindableSwitchElement", ["fea-tv-switch"], r_fix_sw_dt, [r_standby_el, r_match_el]
    )
    fsw_dt = copy.deepcopy(tpl_switch)
    fsw_dt["rid"] = r_fix_sw_dt
    fswd = fsw_dt["data"]
    fswd["uxmlAssetId"] = 710275005
    fswd["name"] = "fea-tv-fixture-switch"
    fswd["name_UxmlAttributeFlags"] = 1
    fswd["AlwaysInstantiate"] = 0
    fswd["VisibilityType"] = 0
    fswd["BindDirectAsMask"] = 0
    fswd["InvertDirectBinding"] = 0
    fswd["Binding"] = {
        "m_kind": 1,
        "m_direct": {"Path": {"m_path": "fixture"}, "Nullable": 0},
        "m_visualFunction": {
            "m_target": {"m_guid": ""},
            "m_inputs": {"m_variable": {"m_argumentBytes": []}},
            "m_outputs": {"m_variable": {"m_argumentBytes": []}},
        },
    }
    fswd["Binding_UxmlAttributeFlags"] = 1
    pa_new.extend([fsw_el, fsw_dt])

    # Standby child (when no upcoming fixture / unemployed)
    pa_new.extend(make_ve_pair(r_standby_el, r_standby_dt, r_fix_sw_el, 710275006, "fea-tv-standby", ["fea-tv-standby"], [r_standby_lbl_el]))
    pa_new.extend(make_label_pair(r_standby_lbl_el, r_standby_lbl_dt, r_standby_el, 710275007, "FEA BROADCAST · CH 27", ["fea-tv-standby-label"]))

    # Match child: Live Stadium Photo SIImage (behind) + native MatchPreviewCardHeader (foreground)
    pa_new.extend(make_ve_pair(r_match_el, r_match_dt, r_fix_sw_el, 710275008, "fea-tv-match", ["fea-tv-match"], [r_stad_remap_el, r_card_el]))

    # Live match-venue stadium background via DynamicReferenceToAddressableID (Kit2D, DynamicReference) -> graphics/pictures/team/<home_id>/kits/fea-stadium
    sr_el = make_ve_asset(
        r_stad_remap_el, r_match_el, 710275014, "SI.Bindable.BindingRemapper", ["fea-tv-stadium-wrap"], r_stad_remap_dt, [r_stad_img_el]
    )
    sr_dt = copy.deepcopy(tpl_remapper)
    sr_dt["rid"] = r_stad_remap_dt
    sr_dt["data"]["uxmlAssetId"] = 710275014
    sr_dt["data"]["name"] = "fea-tv-stadium-remapper"
    sr_dt["data"]["name_UxmlAttributeFlags"] = 1
    sr_dt["data"]["pickingMode"] = 1
    sr_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
    sr_dt["data"]["Mappings"] = [{
        "m_serialisedType": 0,
        "from": "fea_home",
        "to": {"m_path": "fixture.HomeTeam"},
        "type": {"id": 1145176088},
    }]
    sr_dt["data"]["Mappings_UxmlAttributeFlags"] = 1

    si_el = make_ve_asset(
        r_stad_img_el, r_stad_remap_el, 710275015, "SI.Bindable.SIImage", ["fea-tv-stadium-bg"], r_stad_img_dt, []
    )
    si_dt = copy.deepcopy(tpl_siimage)
    si_dt["rid"] = r_stad_img_dt
    sid = si_dt["data"]
    sid["uxmlAssetId"] = 710275015
    sid["name"] = "fea-tv-stadium-bg"
    sid["name_UxmlAttributeFlags"] = 1
    sid["pickingMode"] = 1
    sid["pickingMode_UxmlAttributeFlags"] = 1
    if "source" in sid:
        sid["source"] = {"m_FileID": 0, "m_PathID": 0}
        sid["source_UxmlAttributeFlags"] = 0
    if "scaleMode" in sid:
        sid["scaleMode"] = 1  # Unity ScaleMode.ScaleAndCrop (centered, fills TV glass cleanly)
        sid["scaleMode_UxmlAttributeFlags"] = 1
    if "ScaleMode" in sid:
        sid["ScaleMode"] = 1  # SIImage ScaleMode.ScaleAndCrop
        sid["ScaleMode_UxmlAttributeFlags"] = 1
    if "uv_UxmlAttributeFlags" in sid:
        sid["uv_UxmlAttributeFlags"] = 0
    sid["Binding"] = {
        "m_kind": 2,
        "m_direct": {"Path": {"m_path": ""}, "Nullable": 0},
        "m_visualFunction": {
            # Team kit image via DynamicReference (NOT UniqueId/DynamicNumber):
            # ResourceType 6 (Kit2D) -> graphics/pictures/team/<id>/kits/fea-stadium
            "m_target": {"m_guid": "6579775e848422d42a8a5ab277ded932"},
            "m_inputs": {
                "m_variable": {
                    "m_argumentBytes": build_dyn_kit_image_args("fea_home.KitHome", 6, "fea-stadium", False)
                }
            },
            "m_outputs": {"m_variable": {"m_argumentBytes": []}},
        },
    }
    sid["Binding_UxmlAttributeFlags"] = 1
    pa_new.extend([sr_el, sr_dt, si_el, si_dt])

    card_el = copy.deepcopy(tpl_tmpl_el)
    card_el["rid"] = r_card_el
    card_el["data"]["m_Id"] = 710275009
    card_el["data"]["m_Parent"] = {"rid": r_match_el}
    card_el["data"]["m_Children"] = []
    card_el["data"]["m_RuleIndex"] = -1
    card_el["data"]["m_Classes"] = ["fea-tv-card"]
    card_el["data"]["m_SerializedData"] = {"rid": r_card_dt}
    card_el["data"]["m_TemplateAlias"] = "MatchPreviewCardHeader"
    card_dt = copy.deepcopy(tpl_tmpl_data)
    card_dt["rid"] = r_card_dt
    card_dt["data"]["uxmlAssetId"] = 710275009
    card_dt["data"]["name"] = "fea-tv-card"
    card_dt["data"]["name_UxmlAttributeFlags"] = 1
    card_dt["data"]["pickingMode"] = 0
    card_dt["data"]["pickingMode_UxmlAttributeFlags"] = 0
    card_dt["data"]["templateId"] = "MatchPreviewCardHeader"
    card_dt["data"]["templateId_UxmlAttributeFlags"] = 1
    pa_new.extend([card_el, card_dt])

    # Top-left Club Broadcast TV Bug overlay (fea_club -> human.club -> 22 SIStyleSetters -> .fea-tv-bug-logo)
    pa_new.extend(make_ve_pair(r_bug_anc_el, r_bug_anc_dt, r_clip_el, 710275010, "fea-tv-bug-anchor", ["fea-tv-bug-anchor"], [r_club_remap_el], ignore_picking=True))
    cr_el = make_ve_asset(
        r_club_remap_el, r_bug_anc_el, 710275011, "SI.Bindable.BindingRemapper", ["fea-tv-bug-setter"], r_club_remap_dt, [first_setter_rid]
    )
    cr_dt = copy.deepcopy(tpl_remapper)
    cr_dt["rid"] = r_club_remap_dt
    cr_dt["data"]["uxmlAssetId"] = 710275011
    cr_dt["data"]["name"] = "fea-tv-club-remapper"
    cr_dt["data"]["name_UxmlAttributeFlags"] = 1
    cr_dt["data"]["pickingMode"] = 1
    cr_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
    cr_dt["data"]["Mappings"] = [{
        "m_serialisedType": 0,
        "from": "fea_club",
        "to": {"m_path": "human.club"},
        "type": {"id": 1145176067},
    }]
    cr_dt["data"]["Mappings_UxmlAttributeFlags"] = 1
    pa_new.extend([cr_el, cr_dt])
    pa_new.extend(setter_chain)
    pa_new.extend(make_ve_pair(r_bug_logo_el, r_bug_logo_dt, setter_parent, 710275012, "fea-tv-bug-logo", ["fea-tv-bug-logo"], [], ignore_picking=True))

    # Retro CRT Bezel Frame Overlay (click-through)
    pa_new.extend(make_ve_pair(r_bezel_el, r_bezel_dt, r_shell_el, 710275013, "fea-tv-bezel", ["fea-tv-bezel"], [], ignore_picking=True))

    # League Fixtures widget in bottom-left LHS ([1016]), bound automatically to `comp` (synced with League Table dropdown!)
    lfix_el = copy.deepcopy(tpl_tmpl_el)
    lfix_el["rid"] = r_lfix_el
    lfix_el["data"]["m_Id"] = 710275016
    lfix_el["data"]["m_Parent"] = {"rid": 1016}
    lfix_el["data"]["m_Children"] = []
    lfix_el["data"]["m_RuleIndex"] = -1
    lfix_el["data"]["m_Classes"] = ["fea-portal-league-fixtures"]
    lfix_el["data"]["m_SerializedData"] = {"rid": r_lfix_dt}
    lfix_el["data"]["m_TemplateAlias"] = "CompetitionSiteFixturesTile_4x6"
    lfix_dt = copy.deepcopy(tpl_tmpl_data)
    lfix_dt["rid"] = r_lfix_dt
    lfix_dt["data"]["uxmlAssetId"] = 710275016
    lfix_dt["data"]["name"] = "fea-portal-league-fixtures"
    lfix_dt["data"]["name_UxmlAttributeFlags"] = 1
    lfix_dt["data"]["pickingMode"] = 0
    lfix_dt["data"]["pickingMode_UxmlAttributeFlags"] = 0
    lfix_dt["data"]["templateId"] = "CompetitionSiteFixturesTile_4x6"
    lfix_dt["data"]["templateId_UxmlAttributeFlags"] = 1
    pa_new.extend([lfix_el, lfix_dt])
    pa_by_rid[1016]["data"]["m_Children"] = [{"rid": r_lfix_el}]

    # Insert FEA TV Stage at index 0 of [1008] (above [1014] bottom row)
    pa_by_rid[1008]["data"]["m_Children"].insert(0, {"rid": r_stage_el})
    pa_refs.extend(pa_new)
    objs[PID_PORTAL_ADAPTIVE].save_typetree(t_pa)

    # =========================================================================
    # VTAs 5, 6, 7: Clean-Room Tactics Pitch Player Card
    #   - TacticsPositionCombined  (pid=3127595210179668386) -> Combined view
    #   - TacticsPositionDetailed  (pid=-8273082868742719783) -> IP/OOP/Dual hero
    #   - PositionIndicatorDetails (pid=1476694543497088899) -> IP/OOP/Dual details
    #
    # Original Fea 2.0 layout (zero third-party copying):
    #   1) Player Face Portrait (PersonPicture) + miniature corner Nation Flag
    #      to the left of the kit (hidden automatically on empty slots).
    #   2) Real 2D Match-Adaptive Kit (Team.KitHome / Team.KitAway via
    #      Team.NextMatchLocation + Team.KitHomeGK for GK) overlaid inside
    #      FMTacticsShirt with crisp squad number (ghostsquadnumber).
    #   3) Horizontal Linear Condition Bar (SIProgressBar, 0..100, color-graded
    #      Red->Orange->Yellow->Green) directly UNDER the 5 stars.
    #   4) Prominent Left & Right Foot Power Boots centered directly UNDER
    #      the player name.
    # =========================================================================
    foot_refs = {r["rid"]: r for r in donor_trees[PID_DONOR_FOOT]["references"]["RefIds"]}
    tpl_left_foot_dt = copy.deepcopy(foot_refs[foot_refs[1011]["data"]["m_SerializedData"]["rid"]])
    tpl_right_foot_dt = copy.deepcopy(foot_refs[foot_refs[1012]["data"]["m_SerializedData"]["rid"]])

    bar_refs = {r["rid"]: r for r in donor_trees[PID_DONOR_SUIT_BAR]["references"]["RefIds"]}
    tpl_progbar_dt = copy.deepcopy(bar_refs[bar_refs[1002]["data"]["m_SerializedData"]["rid"]])

    upc_refs = {r["rid"]: r for r in donor_trees[PID_DONOR_UPCOMING]["references"]["RefIds"]}
    tpl_sivis_home_dt = copy.deepcopy(upc_refs[upc_refs[1077]["data"]["m_SerializedData"]["rid"]])
    tpl_sivis_away_dt = copy.deepcopy(upc_refs[upc_refs[1078]["data"]["m_SerializedData"]["rid"]])
    tpl_kit_home_dt = copy.deepcopy(upc_refs[upc_refs[1113]["data"]["m_SerializedData"]["rid"]])
    tpl_kit_away_dt = copy.deepcopy(upc_refs[upc_refs[1115]["data"]["m_SerializedData"]["rid"]])

    flg_refs = {r["rid"]: r for r in donor_trees[PID_DONOR_FILLED_LG]["references"]["RefIds"]}
    tpl_kit_gk_dt = copy.deepcopy(flg_refs[1027])

    # Clean SIVisible template from TacticsPositionCombined [1031]
    tpc_refs_init = {r["rid"]: r for r in trees[PID_TACTICS_POS_COMBINED]["references"]["RefIds"]}
    tpl_sivis_direct = copy.deepcopy(tpc_refs_init[tpc_refs_init[1031]["data"]["m_SerializedData"]["rid"]])

    def make_sivis_direct(el_rid: int, dt_rid: int, parent_rid: int, eid: int, name: str, classes: list[str], children: list[int], path: str, ignore_picking: bool = True):
        el = make_ve_asset(el_rid, parent_rid, eid, "SI.Bindable.SIVisible", classes, dt_rid, children)
        dt = copy.deepcopy(tpl_sivis_direct)
        dt["rid"] = dt_rid
        d = dt["data"]
        d["uxmlAssetId"] = eid
        d["name"] = name
        d["name_UxmlAttributeFlags"] = 1
        d["pickingMode"] = 1 if ignore_picking else 0
        d["pickingMode_UxmlAttributeFlags"] = 1 if ignore_picking else 0
        d["InvertDirectBinding"] = 0
        d["InvertDirectBinding_UxmlAttributeFlags"] = 0
        d["Binding"] = {
            "m_kind": 1,
            "m_direct": {"Path": {"m_path": path}, "Nullable": 0},
            "m_visualFunction": {
                "m_target": {"m_guid": ""},
                "m_inputs": {"m_variable": {"m_argumentBytes": []}},
                "m_outputs": {"m_variable": {"m_argumentBytes": []}},
            },
        }
        d["Binding_UxmlAttributeFlags"] = 1
        return [el, dt]

    def add_tactics_card_enhancements(
        tt: dict,
        draggable_rid: int,
        row_rid: int,
        ip_role_rid: int,
        shirt_rid: int,
        oop_role_rid: int,
        id_base: int,
    ) -> None:
        """
        Clean-room Tactics Pitch Player Card:
          - Stacked IP (top) + OOP (bottom) Role Movement Icons to the LEFT of Player Face
          - Clean 34x34 Player Face (no flag) + Live Match-Adaptive Real 2D Kit & crisp Number
          - Colored Green/Yellow/Red L+R Boots:
              * Outfield players: centered directly UNDER the card (never overlaps Player Name!)
              * Goalkeeper only: cleanly to the LEFT of GK's face (so it never clips off pitch bottom!)
          - Full-size vanilla 5 Stars (no battery bar)
        """
        if not any(u.get("alias") == "PersonPicture" for u in tt["m_Usings"]):
            tt["m_Usings"].append({
                "alias": "PersonPicture",
                "path": "a3126e03e5bea6348ba86f23b5c5d7de",
                "asset": {"m_FileID": 0, "m_PathID": 0},
            })

        refs = tt["references"]["RefIds"]
        by_rid = {r["rid"]: r for r in refs}
        next_rid = max(r["rid"] for r in refs) + 20
        added: list[dict] = []

        def alloc2() -> tuple[int, int]:
            nonlocal next_rid
            a, b = next_rid, next_rid + 1
            next_rid += 2
            return a, b

        def make_boots_pair(parent_rid: int, eid_start: int, wrap_cls: str) -> int:
            """Create BindingRemapper(Player -> position.Player) with Green/Yellow/Red L+R boot SIStyleSetters."""
            r_brem_el, r_brem_dt = alloc2()
            r_lset_el, r_lset_dt = alloc2()
            r_lico_el, r_lico_dt = alloc2()
            r_rset_el, r_rset_dt = alloc2()
            r_rico_el, r_rico_dt = alloc2()

            brem_el = make_ve_asset(
                r_brem_el, parent_rid, eid_start, "SI.Bindable.BindingRemapper",
                [wrap_cls], r_brem_dt, [r_lset_el, r_rset_el],
            )
            brem_dt = copy.deepcopy(tpl_remapper)
            brem_dt["rid"] = r_brem_dt
            brem_dt["data"]["uxmlAssetId"] = eid_start
            brem_dt["data"]["name"] = wrap_cls
            brem_dt["data"]["name_UxmlAttributeFlags"] = 1
            brem_dt["data"]["pickingMode"] = 1
            brem_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
            brem_dt["data"]["Mappings"] = [{
                "m_serialisedType": 0,
                "from": "Player",
                "to": {"m_path": "position.Player"},
                "type": {"id": 1145176065},
            }]
            brem_dt["data"]["Mappings_UxmlAttributeFlags"] = 1

            lset_el = make_ve_asset(
                r_lset_el, r_brem_el, eid_start + 1, "SI.Bindable.SIStyleSetter",
                ["fea-pitch-boot-slot"], r_lset_dt, [r_lico_el],
            )
            lset_dt = copy.deepcopy(tpl_stylesetter)
            lset_dt["rid"] = r_lset_dt
            lset_dt["data"]["uxmlAssetId"] = eid_start + 1
            lset_dt["data"]["name"] = "fea-pitch-left-boot-setter"
            lset_dt["data"]["name_UxmlAttributeFlags"] = 1
            lset_dt["data"]["pickingMode"] = 1
            lset_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
            lset_dt["data"]["BindFunction"] = {
                "m_target": {"m_guid": "e930251618f03ce409af91c288df22bb"},
                "m_inputs": {
                    "m_variable": {
                        "m_argumentBytes": build_int_range_style_args(
                            "Player.Footedness.LeftFootedness",
                            "106526b643a418c4c8e20bbdcd5ca56d",
                            "XXLLeftImage",
                        )
                    }
                },
                "m_outputs": {"m_variable": {"m_argumentBytes": []}},
            }
            lset_dt["data"]["BindFunction_UxmlAttributeFlags"] = 1
            added.extend(
                make_ve_pair(
                    r_lico_el, r_lico_dt, r_lset_el, eid_start + 2, "fea-boot-left",
                    ["fea-boot-icon", "fea-boot-left"], [], ignore_picking=True,
                )
            )

            rset_el = make_ve_asset(
                r_rset_el, r_brem_el, eid_start + 3, "SI.Bindable.SIStyleSetter",
                ["fea-pitch-boot-slot"], r_rset_dt, [r_rico_el],
            )
            rset_dt = copy.deepcopy(tpl_stylesetter)
            rset_dt["rid"] = r_rset_dt
            rset_dt["data"]["uxmlAssetId"] = eid_start + 3
            rset_dt["data"]["name"] = "fea-pitch-right-boot-setter"
            rset_dt["data"]["name_UxmlAttributeFlags"] = 1
            rset_dt["data"]["pickingMode"] = 1
            rset_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
            rset_dt["data"]["BindFunction"] = {
                "m_target": {"m_guid": "e930251618f03ce409af91c288df22bb"},
                "m_inputs": {
                    "m_variable": {
                        "m_argumentBytes": build_int_range_style_args(
                            "Player.Footedness.RightFootedness",
                            "106526b643a418c4c8e20bbdcd5ca56d",
                            "XXLRightImage",
                        )
                    }
                },
                "m_outputs": {"m_variable": {"m_argumentBytes": []}},
            }
            rset_dt["data"]["BindFunction_UxmlAttributeFlags"] = 1
            added.extend(
                make_ve_pair(
                    r_rico_el, r_rico_dt, r_rset_el, eid_start + 4, "fea-boot-right",
                    ["fea-boot-icon", "fea-boot-right"], [], ignore_picking=True,
                )
            )
            added.extend([brem_el, brem_dt, lset_el, lset_dt, rset_el, rset_dt])
            return r_brem_el

        def make_gk_switch(parent_rid: int, eid: int, name: str, cls: str, child0: int, child1: int) -> int:
            r_sw_el, r_sw_dt = alloc2()
            sw_el = make_ve_asset(
                r_sw_el, parent_rid, eid, "SI.Bindable.BindableSwitchElement",
                [cls], r_sw_dt, [child0, child1],
            )
            sw_dt = copy.deepcopy(tpl_switch)
            sw_dt["rid"] = r_sw_dt
            swd = sw_dt["data"]
            swd["uxmlAssetId"] = eid
            swd["name"] = name
            swd["name_UxmlAttributeFlags"] = 1
            swd["pickingMode"] = 1
            swd["pickingMode_UxmlAttributeFlags"] = 1
            swd["AlwaysInstantiate"] = 0
            swd["VisibilityType"] = 0
            swd["BindDirectAsMask"] = 0
            swd["InvertDirectBinding"] = 0
            swd["Binding"] = {
                "m_kind": 1,
                "m_direct": {"Path": {"m_path": "tactic.UseGoalkeeperShirt"}, "Nullable": 0},
                "m_visualFunction": {
                    "m_target": {"m_guid": ""},
                    "m_inputs": {"m_variable": {"m_argumentBytes": []}},
                    "m_outputs": {"m_variable": {"m_argumentBytes": []}},
                },
            }
            swd["Binding_UxmlAttributeFlags"] = 1
            added.extend([sw_el, sw_dt])
            return r_sw_el

        # --- A. Stack IP (top) & OOP (bottom) Role Movement Icons cleanly to the LEFT of Face ---
        r_rcol_el, r_rcol_dt = alloc2()
        row_kids = by_rid[row_rid]["data"]["m_Children"]
        row_kids[:] = [c for c in row_kids if c["rid"] not in (ip_role_rid, oop_role_rid)]
        by_rid[ip_role_rid]["data"]["m_Parent"] = {"rid": r_rcol_el}
        by_rid[oop_role_rid]["data"]["m_Parent"] = {"rid": r_rcol_el}
        if "fea-pitch-role-item" not in by_rid[ip_role_rid]["data"]["m_Classes"]:
            by_rid[ip_role_rid]["data"]["m_Classes"].append("fea-pitch-role-item")
        if "fea-pitch-role-item" not in by_rid[oop_role_rid]["data"]["m_Classes"]:
            by_rid[oop_role_rid]["data"]["m_Classes"].append("fea-pitch-role-item")
        added.extend(
            make_ve_pair(
                r_rcol_el, r_rcol_dt, row_rid, id_base + 50, "fea-pitch-role-icons-col",
                ["fea-pitch-role-icons-col"], [ip_role_rid, oop_role_rid], ignore_picking=True,
            )
        )

        # --- B. GK-only left boots + Clean Player Face Portrait (NO flag!) left of 2D Kit ---
        r_fvis_el, r_fvis_dt = alloc2()
        r_gk_empty_el, r_gk_empty_dt = alloc2()
        r_frem_el, r_frem_dt = alloc2()
        r_face_el, r_face_dt = alloc2()

        # Allocate switch container RIDs by building children first
        r_gksw_el, r_gksw_dt = alloc2()
        r_gk_boots_el = make_boots_pair(r_gksw_el, id_base + 2, "fea-pitch-boots-gk")
        added.extend(
            make_ve_pair(
                r_gk_empty_el, r_gk_empty_dt, r_gksw_el, id_base + 7, "fea-pitch-empty",
                ["fea-pitch-empty"], [], ignore_picking=True,
            )
        )
        gksw_el = make_ve_asset(
            r_gksw_el, r_fvis_el, id_base + 8, "SI.Bindable.BindableSwitchElement",
            ["fea-pitch-gk-boots-switch"], r_gksw_dt, [r_gk_empty_el, r_gk_boots_el],
        )
        gksw_dt = copy.deepcopy(tpl_switch)
        gksw_dt["rid"] = r_gksw_dt
        gkswd = gksw_dt["data"]
        gkswd["uxmlAssetId"] = id_base + 8
        gkswd["name"] = "fea-pitch-gk-boots-switch"
        gkswd["name_UxmlAttributeFlags"] = 1
        gkswd["pickingMode"] = 1
        gkswd["pickingMode_UxmlAttributeFlags"] = 1
        gkswd["AlwaysInstantiate"] = 0
        gkswd["VisibilityType"] = 0
        gkswd["BindDirectAsMask"] = 0
        gkswd["InvertDirectBinding"] = 0
        gkswd["Binding"] = {
            "m_kind": 1,
            "m_direct": {"Path": {"m_path": "tactic.UseGoalkeeperShirt"}, "Nullable": 0},
            "m_visualFunction": {
                "m_target": {"m_guid": ""},
                "m_inputs": {"m_variable": {"m_argumentBytes": []}},
                "m_outputs": {"m_variable": {"m_argumentBytes": []}},
            },
        }
        gkswd["Binding_UxmlAttributeFlags"] = 1
        added.extend([gksw_el, gksw_dt])

        added.extend(
            make_sivis_direct(
                r_fvis_el, r_fvis_dt, row_rid, id_base + 1, "fea-pitch-hero-left",
                ["fea-pitch-hero-left"], [r_gksw_el, r_frem_el], "position.Player", ignore_picking=True,
            )
        )

        # Clean Player Face Portrait (no nationality flag)
        frem_el = make_ve_asset(
            r_frem_el, r_fvis_el, id_base + 9, "SI.Bindable.BindingRemapper",
            ["fea-pitch-face-remap"], r_frem_dt, [r_face_el],
        )
        frem_dt = copy.deepcopy(tpl_remapper)
        frem_dt["rid"] = r_frem_dt
        frem_dt["data"]["uxmlAssetId"] = id_base + 9
        frem_dt["data"]["name"] = "fea-pitch-face-remap"
        frem_dt["data"]["name_UxmlAttributeFlags"] = 1
        frem_dt["data"]["pickingMode"] = 1
        frem_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
        frem_dt["data"]["Mappings"] = [{
            "m_serialisedType": 0,
            "from": "person",
            "to": {"m_path": "position.Player"},
            "type": {"id": 1145176065},
        }]
        frem_dt["data"]["Mappings_UxmlAttributeFlags"] = 1

        face_el = copy.deepcopy(tpl_tmpl_el)
        face_el["rid"] = r_face_el
        face_el["data"]["m_Id"] = id_base + 60
        face_el["data"]["m_Parent"] = {"rid": r_frem_el}
        face_el["data"]["m_Children"] = []
        face_el["data"]["m_RuleIndex"] = -1
        face_el["data"]["m_Classes"] = ["fea-pitch-face-portrait"]
        face_el["data"]["m_SerializedData"] = {"rid": r_face_dt}
        face_el["data"]["m_TemplateAlias"] = "PersonPicture"
        face_dt = copy.deepcopy(tpl_tmpl_data)
        face_dt["rid"] = r_face_dt
        face_dt["data"]["uxmlAssetId"] = id_base + 60
        face_dt["data"]["name"] = "fea-pitch-face-portrait"
        face_dt["data"]["name_UxmlAttributeFlags"] = 1
        face_dt["data"]["pickingMode"] = 1
        face_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
        face_dt["data"]["templateId"] = "PersonPicture"
        face_dt["data"]["templateId_UxmlAttributeFlags"] = 1
        added.extend([frem_el, frem_dt, face_el, face_dt])

        # Insert [GK Boots + Borderless Face] right before FMTacticsShirt,
        # and [Stacked IP (top) / OOP (bottom) Role Movement Icons] right AFTER FMTacticsShirt
        s_idx = next(i for i, c in enumerate(row_kids) if c["rid"] == shirt_rid)
        row_kids.insert(s_idx, {"rid": r_fvis_el})
        row_kids.insert(s_idx + 2, {"rid": r_rcol_el})

        # --- C. Outfield-ONLY Colored L/R Boots floating cleanly directly UNDER the card ---
        r_bvis_el, r_bvis_dt = alloc2()
        r_bsw_el, r_bsw_dt = alloc2()
        r_out_empty_el, r_out_empty_dt = alloc2()
        r_out_boots_el = make_boots_pair(r_bsw_el, id_base + 70, "fea-pitch-boots-pill")
        added.extend(
            make_ve_pair(
                r_out_empty_el, r_out_empty_dt, r_bsw_el, id_base + 76, "fea-pitch-empty",
                ["fea-pitch-empty"], [], ignore_picking=True,
            )
        )
        bsw_el = make_ve_asset(
            r_bsw_el, r_bvis_el, id_base + 77, "SI.Bindable.BindableSwitchElement",
            ["fea-pitch-bottom-boots-switch"], r_bsw_dt, [r_out_boots_el, r_out_empty_el],
        )
        bsw_dt = copy.deepcopy(tpl_switch)
        bsw_dt["rid"] = r_bsw_dt
        bswd = bsw_dt["data"]
        bswd["uxmlAssetId"] = id_base + 77
        bswd["name"] = "fea-pitch-bottom-boots-switch"
        bswd["name_UxmlAttributeFlags"] = 1
        bswd["pickingMode"] = 1
        bswd["pickingMode_UxmlAttributeFlags"] = 1
        bswd["AlwaysInstantiate"] = 0
        bswd["VisibilityType"] = 0
        bswd["BindDirectAsMask"] = 0
        bswd["InvertDirectBinding"] = 0
        bswd["Binding"] = {
            "m_kind": 1,
            "m_direct": {"Path": {"m_path": "tactic.UseGoalkeeperShirt"}, "Nullable": 0},
            "m_visualFunction": {
                "m_target": {"m_guid": ""},
                "m_inputs": {"m_variable": {"m_argumentBytes": []}},
                "m_outputs": {"m_variable": {"m_argumentBytes": []}},
            },
        }
        bswd["Binding_UxmlAttributeFlags"] = 1
        added.extend([bsw_el, bsw_dt])
        added.extend(
            make_sivis_direct(
                r_bvis_el, r_bvis_dt, draggable_rid, id_base + 78, "fea-pitch-boots-bottom",
                ["fea-pitch-boots-bottom"], [r_bsw_el], "position.Player", ignore_picking=True,
            )
        )
        if "fea-pitch-card-host" not in by_rid[draggable_rid]["data"]["m_Classes"]:
            by_rid[draggable_rid]["data"]["m_Classes"].append("fea-pitch-card-host")
        by_rid[draggable_rid]["data"]["m_Children"].append({"rid": r_bvis_el})

        # --- B. Match-Adaptive Real 2D Kit Overlay inside FMTacticsShirt ---
        r_kwrap_el, r_kwrap_dt = alloc2()
        r_ksw_el, r_ksw_dt = alloc2()
        r_kout_el, r_kout_dt = alloc2()
        r_vh_el, r_vh_dt = alloc2()
        r_ih_el, r_ih_dt = alloc2()
        r_va_el, r_va_dt = alloc2()
        r_ia_el, r_ia_dt = alloc2()
        r_igk_el, r_igk_dt = alloc2()
        r_num_el, r_num_dt = alloc2()

        added.extend(
            make_ve_pair(
                r_kwrap_el, r_kwrap_dt, shirt_rid, id_base + 10, "fea-pitch-kit-wrap",
                ["fea-pitch-kit-wrap"], [r_ksw_el, r_num_el], ignore_picking=True,
            )
        )
        ksw_el = make_ve_asset(
            r_ksw_el, r_kwrap_el, id_base + 11, "SI.Bindable.BindableSwitchElement",
            ["fea-pitch-kit-switch"], r_ksw_dt, [r_kout_el, r_igk_el],
        )
        ksw_dt = copy.deepcopy(tpl_switch)
        ksw_dt["rid"] = r_ksw_dt
        kswd = ksw_dt["data"]
        kswd["uxmlAssetId"] = id_base + 11
        kswd["name"] = "fea-pitch-kit-switch"
        kswd["name_UxmlAttributeFlags"] = 1
        kswd["pickingMode"] = 1
        kswd["pickingMode_UxmlAttributeFlags"] = 1
        kswd["AlwaysInstantiate"] = 0
        kswd["VisibilityType"] = 0
        kswd["BindDirectAsMask"] = 0
        kswd["InvertDirectBinding"] = 0
        kswd["Binding"] = {
            "m_kind": 1,
            "m_direct": {"Path": {"m_path": "tactic.UseGoalkeeperShirt"}, "Nullable": 0},
            "m_visualFunction": {
                "m_target": {"m_guid": ""},
                "m_inputs": {"m_variable": {"m_argumentBytes": []}},
                "m_outputs": {"m_variable": {"m_argumentBytes": []}},
            },
        }
        kswd["Binding_UxmlAttributeFlags"] = 1
        added.extend([ksw_el, ksw_dt])

        # Outfield Home / Away switch via Team.NextMatchLocation (!=2 Home, ==2 Away)
        added.extend(
            make_ve_pair(
                r_kout_el, r_kout_dt, r_ksw_el, id_base + 12, "fea-pitch-kit-outfield",
                ["fea-pitch-kit-outfield"], [r_vh_el, r_va_el], ignore_picking=True,
            )
        )

        vh_el = make_ve_asset(r_vh_el, r_kout_el, id_base + 13, "SI.Bindable.SIVisible", ["fea-pitch-kit-slot"], r_vh_dt, [r_ih_el])
        vh_dt = copy.deepcopy(tpl_sivis_home_dt)
        vh_dt["rid"] = r_vh_dt
        vh_dt["data"]["uxmlAssetId"] = id_base + 13
        vh_dt["data"]["name"] = "fea-pitch-kit-home-vis"
        vh_dt["data"]["name_UxmlAttributeFlags"] = 1
        vh_dt["data"]["pickingMode"] = 1
        vh_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1

        ih_el = make_ve_asset(r_ih_el, r_vh_el, id_base + 14, "SI.Bindable.SIImage", ["fea-pitch-kit-2d"], r_ih_dt, [])
        ih_dt = copy.deepcopy(tpl_kit_home_dt)
        ih_dt["rid"] = r_ih_dt
        ih_dt["data"]["uxmlAssetId"] = id_base + 14
        ih_dt["data"]["name"] = "fea-pitch-kit-home-img"
        ih_dt["data"]["name_UxmlAttributeFlags"] = 1
        ih_dt["data"]["pickingMode"] = 1
        ih_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1

        va_el = make_ve_asset(r_va_el, r_kout_el, id_base + 15, "SI.Bindable.SIVisible", ["fea-pitch-kit-slot"], r_va_dt, [r_ia_el])
        va_dt = copy.deepcopy(tpl_sivis_away_dt)
        va_dt["rid"] = r_va_dt
        va_dt["data"]["uxmlAssetId"] = id_base + 15
        va_dt["data"]["name"] = "fea-pitch-kit-away-vis"
        va_dt["data"]["name_UxmlAttributeFlags"] = 1
        va_dt["data"]["pickingMode"] = 1
        va_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1

        ia_el = make_ve_asset(r_ia_el, r_va_el, id_base + 16, "SI.Bindable.SIImage", ["fea-pitch-kit-2d"], r_ia_dt, [])
        ia_dt = copy.deepcopy(tpl_kit_away_dt)
        ia_dt["rid"] = r_ia_dt
        ia_dt["data"]["uxmlAssetId"] = id_base + 16
        ia_dt["data"]["name"] = "fea-pitch-kit-away-img"
        ia_dt["data"]["name_UxmlAttributeFlags"] = 1
        ia_dt["data"]["pickingMode"] = 1
        ia_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1

        # GK 2D kit (RT=8 Kit2DGK)
        igk_el = make_ve_asset(r_igk_el, r_ksw_el, id_base + 17, "SI.Bindable.SIImage", ["fea-pitch-kit-2d"], r_igk_dt, [])
        igk_dt = copy.deepcopy(tpl_kit_gk_dt)
        igk_dt["rid"] = r_igk_dt
        igk_dt["data"]["uxmlAssetId"] = id_base + 17
        igk_dt["data"]["name"] = "fea-pitch-kit-gk-img"
        igk_dt["data"]["name_UxmlAttributeFlags"] = 1
        igk_dt["data"]["pickingMode"] = 1
        igk_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1

        # Bold shirt number overlay bound to ghostsquadnumber
        num_el = make_ve_asset(r_num_el, r_kwrap_el, id_base + 18, "SI.Bindable.SIText", ["fea-pitch-kit-num"], r_num_dt, [])
        num_dt = copy.deepcopy(tpl_sitext)
        num_dt["rid"] = r_num_dt
        nd = num_dt["data"]
        nd["uxmlAssetId"] = id_base + 18
        nd["name"] = "fea-pitch-kit-num"
        nd["name_UxmlAttributeFlags"] = 1
        nd["pickingMode"] = 1
        nd["pickingMode_UxmlAttributeFlags"] = 1
        nd["text"] = ""
        nd["text_UxmlAttributeFlags"] = 0
        nd["TextBinding"] = {
            "m_kind": 1,
            "m_direct": {"Path": {"m_path": "ghostsquadnumber"}, "Nullable": 0},
            "m_visualFunction": {
                "m_target": {"m_guid": ""},
                "m_inputs": {"m_variable": {"m_argumentBytes": []}},
                "m_outputs": {"m_variable": {"m_argumentBytes": []}},
            },
        }
        nd["TextBinding_UxmlAttributeFlags"] = 1

        added.extend([vh_el, vh_dt, ih_el, ih_dt, va_el, va_dt, ia_el, ia_dt, igk_el, igk_dt, num_el, num_dt])

        # Insert kit overlay at index 0 of FMTacticsShirt (behind click button) and tag FMTacticsShirt
        if "fea-pitch-shirt-host" not in by_rid[shirt_rid]["data"]["m_Classes"]:
            by_rid[shirt_rid]["data"]["m_Classes"].append("fea-pitch-shirt-host")
        by_rid[shirt_rid]["data"]["m_Children"].insert(0, {"rid": r_kwrap_el})
        refs.extend(added)

    # Apply to VTA 5: TacticsPositionCombined (Combined view)
    add_tactics_card_enhancements(
        trees[PID_TACTICS_POS_COMBINED],
        draggable_rid=1016,
        row_rid=1021,
        ip_role_rid=1029,
        shirt_rid=1030,
        oop_role_rid=1033,
        id_base=710278000,
    )
    objs[PID_TACTICS_POS_COMBINED].save_typetree(trees[PID_TACTICS_POS_COMBINED])

    # Apply to VTA 6: TacticsPositionDetailed (IP / OOP / Dual views — PositionIndicatorDetails stays 100% vanilla!)
    add_tactics_card_enhancements(
        trees[PID_TACTICS_POS_DETAILED],
        draggable_rid=1010,
        row_rid=1018,
        ip_role_rid=1024,
        shirt_rid=1025,
        oop_role_rid=1028,
        id_base=710278200,
    )
    objs[PID_TACTICS_POS_DETAILED].save_typetree(trees[PID_TACTICS_POS_DETAILED])

    # =========================================================================
    # VTAs 7, 8, 9, 10: Architectural Luxury Trophy Museum & 3D Framed Stadiums
    #   - VTA 7: ClubHistoryHonoursBlock    (-8436403980044243281)
    #   - VTA 8: ClubHistoryHonourCardRow   (-5495443699739417454)
    #   - VTA 9: ClubSiteBlock              (-8334206648415311334)
    #   - VTA 10: ClubFacilitiesStadiumBlock (842729329978726613)
    # =========================================================================
    def build_wrapped_list_binding_args(binding_path: str) -> list[int]:
        """Encode 2-arg inputs for VF 36a81e80154fa1d4e9a3b0cdea217c5b (WrappedObjectList)."""
        t0 = b"SI.Bindable.BindingKeyVisualArg"
        arg0 = bytes([len(t0)]) + t0 + b"\x00"
        t1 = b"SI.VisualScripting.GenericVisualArg`1[SI.Bindable.BindingPath]"
        pb = binding_path.encode("utf-8")
        arg1 = bytes([len(t1)]) + t1 + bytes([1, len(pb)]) + pb
        out = bytearray([2])
        for a in (arg0, arg1):
            out.extend(struct.pack("<I", len(a)))
            out.extend(a)
        return list(out)

    wrapped_donor_refs = {r["rid"]: r for r in donor_trees[PID_DONOR_WRAPPED]["references"]["RefIds"]}
    tpl_wrapped_dt = copy.deepcopy(wrapped_donor_refs[wrapped_donor_refs[1016]["data"]["m_SerializedData"]["rid"]])

    club_site_init_refs = {r["rid"]: r for r in trees[PID_CLUB_SITE_BLOCK]["references"]["RefIds"]}
    tpl_siscroll_dt = copy.deepcopy(club_site_init_refs[club_site_init_refs[1032]["data"]["m_SerializedData"]["rid"]])

    def make_wrapped_honours_list(
        el_rid: int,
        dt_rid: int,
        parent_rid: int,
        eid: int,
        name: str,
        grid_cls: str,
        list_path: str,
        preview_count: int,
    ) -> list[dict]:
        el = make_ve_asset(
            el_rid, parent_rid, eid, "SI.Bindable.WrappedObjectList",
            [grid_cls], dt_rid, [],
        )
        dt = copy.deepcopy(tpl_wrapped_dt)
        dt["rid"] = dt_rid
        d = dt["data"]
        d["uxmlAssetId"] = eid
        d["name"] = name
        d["name_UxmlAttributeFlags"] = 1
        d["pickingMode"] = 0
        d["pickingMode_UxmlAttributeFlags"] = 0
        d["ItemTemplate"] = {
            "m_AssetGUID": "31ffa54435a873f41ac1574b92fc89a8",
            "m_SubObjectName": "",
            "m_SubObjectType": "",
        }
        d["ItemTemplate_UxmlAttributeFlags"] = 1
        d["ExtraItemTemplate"] = {"m_AssetGUID": "", "m_SubObjectName": "", "m_SubObjectType": ""}
        d["VisualFuncBinding"] = {
            "m_target": {"m_guid": "36a81e80154fa1d4e9a3b0cdea217c5b"},
            "m_inputs": {"m_variable": {"m_argumentBytes": build_wrapped_list_binding_args(list_path)}},
            "m_outputs": {"m_variable": {"m_argumentBytes": []}},
        }
        d["VisualFuncBinding_UxmlAttributeFlags"] = 1
        d["ItemUssClassName"] = "fea-vitrine-item"
        d["ItemUssClassName_UxmlAttributeFlags"] = 1
        d["ItemParamName"] = "row"
        d["ItemParamName_UxmlAttributeFlags"] = 1
        d["GridPlacement"] = 0
        d["ItemGridWidth"] = 0
        d["ItemGridHeight"] = 0
        d["NumPreviewElements"] = preview_count
        d["NumPreviewElements_UxmlAttributeFlags"] = 1
        return [el, dt]

    def make_stadium_3d_frame_nodes(
        parent_rid: int,
        rid_start: int,
        id_base: int,
        stage_cls: str,
        team_ref_path: str,
        kit_type: str,
        name_path: str,
        show_facilities: bool = False,
    ) -> tuple[int, int, list[dict]]:
        """Build 3D-framed live Stadium/City card (fea-stadium/feacity + stadium-frame-3d.png + caption + optional Training/Youth 1-20)."""
        cur = rid_start

        def alloc2() -> tuple[int, int]:
            nonlocal cur
            a, b = cur, cur + 1
            cur += 2
            return a, b

        r_stage_el, r_stage_dt = alloc2()
        r_wrap_el, r_wrap_dt = alloc2()
        r_img_el, r_img_dt = alloc2()
        r_bezel_el, r_bezel_dt = alloc2()
        r_cap_el, r_cap_dt = alloc2()
        r_txt_el, r_txt_dt = alloc2()

        nodes: list[dict] = []
        cap_children = [r_txt_el]

        nodes.extend(
            make_ve_pair(
                r_stage_el, r_stage_dt, parent_rid, id_base, stage_cls,
                [stage_cls], [r_wrap_el, r_bezel_el, r_cap_el], ignore_picking=False,
            )
        )
        mode_cls = "fea-club-city-photo-wrap" if kit_type == "feacity" else "fea-tv-stadium-wrap"
        nodes.extend(
            make_ve_pair(
                r_wrap_el, r_wrap_dt, r_stage_el, id_base + 1, "fea-stadium-frame-photo-wrap",
                ["fea-stadium-frame-photo-wrap", mode_cls], [r_img_el], ignore_picking=True,
            )
        )
        img_el = make_ve_asset(
            r_img_el, r_wrap_el, id_base + 2, "SI.Bindable.SIImage",
            ["fea-stadium-frame-photo"], r_img_dt, [],
        )
        img_dt = copy.deepcopy(tpl_siimage)
        img_dt["rid"] = r_img_dt
        sd = img_dt["data"]
        sd["uxmlAssetId"] = id_base + 2
        sd["name"] = "fea-stadium-frame-photo"
        sd["name_UxmlAttributeFlags"] = 1
        sd["pickingMode"] = 1
        sd["pickingMode_UxmlAttributeFlags"] = 1
        if "source" in sd:
            sd["source"] = {"m_FileID": 0, "m_PathID": 0}
            sd["source_UxmlAttributeFlags"] = 0
        if "scaleMode" in sd:
            sd["scaleMode"] = 1
            sd["scaleMode_UxmlAttributeFlags"] = 1
        if "ScaleMode" in sd:
            sd["ScaleMode"] = 1
            sd["ScaleMode_UxmlAttributeFlags"] = 1
        if "uv_UxmlAttributeFlags" in sd:
            sd["uv_UxmlAttributeFlags"] = 0
        sd["Binding"] = {
            "m_kind": 2,
            "m_direct": {"Path": {"m_path": ""}, "Nullable": 0},
            "m_visualFunction": {
                # Team kit image via DynamicReference (NOT UniqueId/DynamicNumber):
                # ResourceType 6 (Kit2D) -> graphics/pictures/team/<id>/kits/<kit_type>
                "m_target": {"m_guid": "6579775e848422d42a8a5ab277ded932"},
                "m_inputs": {
                    "m_variable": {
                        "m_argumentBytes": build_dyn_kit_image_args(team_ref_path, 6, kit_type, False)
                    }
                },
                "m_outputs": {"m_variable": {"m_argumentBytes": []}},
            },
        }
        sd["Binding_UxmlAttributeFlags"] = 1
        nodes.extend([img_el, img_dt])

        nodes.extend(
            make_ve_pair(
                r_bezel_el, r_bezel_dt, r_stage_el, id_base + 3, "fea-stadium-frame-3d-bezel",
                ["fea-stadium-frame-3d-bezel"], [], ignore_picking=True,
            )
        )

        if show_facilities:
            r_fg_el, r_fg_dt = alloc2()
            r_ti_el, r_ti_dt = alloc2()
            r_tl_el, r_tl_dt = alloc2()
            r_tv_el, r_tv_dt = alloc2()
            r_yi_el, r_yi_dt = alloc2()
            r_yl_el, r_yl_dt = alloc2()
            r_yv_el, r_yv_dt = alloc2()
            cap_children.append(r_fg_el)

            nodes.extend(
                make_ve_pair(
                    r_fg_el, r_fg_dt, r_cap_el, id_base + 10, "fea-stadium-fac-group",
                    ["fea-stadium-fac-group"], [r_ti_el, r_yi_el], ignore_picking=True,
                )
            )
            # Training Facility Rating (1..20)
            nodes.extend(
                make_ve_pair(
                    r_ti_el, r_ti_dt, r_fg_el, id_base + 11, "fea-stadium-fac-train",
                    ["fea-stadium-fac-item"], [r_tl_el, r_tv_el], ignore_picking=True,
                )
            )
            tl_el, tl_dt = make_sitext_tid_pair(
                r_tl_el, r_tl_dt, r_ti_el, id_base + 12, 18159, "Training", ["fea-stadium-fac-lbl"]
            )
            tv_el = make_ve_asset(
                r_tv_el, r_ti_el, id_base + 13, "SI.Bindable.SIText", ["fea-stadium-fac-val"], r_tv_dt, []
            )
            tv_dt = copy.deepcopy(tpl_sitext)
            tv_dt["rid"] = r_tv_dt
            tv_dt["data"]["uxmlAssetId"] = id_base + 13
            tv_dt["data"]["name"] = "fea-fac-train-val"
            tv_dt["data"]["name_UxmlAttributeFlags"] = 1
            tv_dt["data"]["pickingMode"] = 1
            tv_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
            tv_dt["data"]["text"] = ""
            tv_dt["data"]["text_UxmlAttributeFlags"] = 0
            tv_dt["data"]["TextBinding"] = {
                "m_kind": 1,
                "m_direct": {"Path": {"m_path": "club.TrainingFacilityRating.Rating"}, "Nullable": 0},
                "m_visualFunction": {
                    "m_target": {"m_guid": ""},
                    "m_inputs": {"m_variable": {"m_argumentBytes": []}},
                    "m_outputs": {"m_variable": {"m_argumentBytes": []}},
                },
            }
            tv_dt["data"]["TextBinding_UxmlAttributeFlags"] = 1
            nodes.extend([tl_el, tl_dt, tv_el, tv_dt])

            # Youth Facility Rating (1..20)
            nodes.extend(
                make_ve_pair(
                    r_yi_el, r_yi_dt, r_fg_el, id_base + 14, "fea-stadium-fac-youth",
                    ["fea-stadium-fac-item"], [r_yl_el, r_yv_el], ignore_picking=True,
                )
            )
            yl_el, yl_dt = make_sitext_tid_pair(
                r_yl_el, r_yl_dt, r_yi_el, id_base + 15, 37542, "Youth", ["fea-stadium-fac-lbl"]
            )
            yv_el = make_ve_asset(
                r_yv_el, r_yi_el, id_base + 16, "SI.Bindable.SIText", ["fea-stadium-fac-val"], r_yv_dt, []
            )
            yv_dt = copy.deepcopy(tpl_sitext)
            yv_dt["rid"] = r_yv_dt
            yv_dt["data"]["uxmlAssetId"] = id_base + 16
            yv_dt["data"]["name"] = "fea-fac-youth-val"
            yv_dt["data"]["name_UxmlAttributeFlags"] = 1
            yv_dt["data"]["pickingMode"] = 1
            yv_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
            yv_dt["data"]["text"] = ""
            yv_dt["data"]["text_UxmlAttributeFlags"] = 0
            yv_dt["data"]["TextBinding"] = {
                "m_kind": 1,
                "m_direct": {"Path": {"m_path": "club.YouthFacilityRating.Rating"}, "Nullable": 0},
                "m_visualFunction": {
                    "m_target": {"m_guid": ""},
                    "m_inputs": {"m_variable": {"m_argumentBytes": []}},
                    "m_outputs": {"m_variable": {"m_argumentBytes": []}},
                },
            }
            yv_dt["data"]["TextBinding_UxmlAttributeFlags"] = 1
            nodes.extend([yl_el, yl_dt, yv_el, yv_dt])

        nodes.extend(
            make_ve_pair(
                r_cap_el, r_cap_dt, r_stage_el, id_base + 4, "fea-stadium-caption-bar",
                ["fea-stadium-caption-bar"], cap_children, ignore_picking=True,
            )
        )
        txt_el = make_ve_asset(
            r_txt_el, r_cap_el, id_base + 5, "SI.Bindable.SIText",
            ["fea-stadium-caption-name"], r_txt_dt, [],
        )
        txt_dt = copy.deepcopy(tpl_sitext)
        txt_dt["rid"] = r_txt_dt
        td = txt_dt["data"]
        td["uxmlAssetId"] = id_base + 5
        td["name"] = "fea-stadium-caption-name"
        td["name_UxmlAttributeFlags"] = 1
        td["pickingMode"] = 1
        td["pickingMode_UxmlAttributeFlags"] = 1
        td["text"] = ""
        td["text_UxmlAttributeFlags"] = 0
        td["TextBinding"] = {
            "m_kind": 1,
            "m_direct": {"Path": {"m_path": name_path}, "Nullable": 0},
            "m_visualFunction": {
                "m_target": {"m_guid": ""},
                "m_inputs": {"m_variable": {"m_argumentBytes": []}},
                "m_outputs": {"m_variable": {"m_argumentBytes": []}},
            },
        }
        td["TextBinding_UxmlAttributeFlags"] = 1
        nodes.extend([txt_el, txt_dt])
        return r_stage_el, cur, nodes

    # --- VTA 7: ClubHistoryHonoursBlock (4-Column Illuminated Spotlight Trophy Gallery) ---
    t_chb = trees[PID_CLUB_HONOURS_BLOCK]
    chb_refs = t_chb["references"]["RefIds"]
    chb_by_rid = {r["rid"]: r for r in chb_refs}
    if "fea-museum-hall" not in chb_by_rid[1002]["data"]["m_Classes"]:
        chb_by_rid[1002]["data"]["m_Classes"].append("fea-museum-hall")
    chb_rid = max(r["rid"] for r in chb_refs) + 20
    r_mscroll_el, r_mscroll_dt = chb_rid, chb_rid + 1
    r_mgrid_el, r_mgrid_dt = chb_rid + 2, chb_rid + 3
    mscroll_el = make_ve_asset(
        r_mscroll_el, 1002, 710279001, "SI.UI.SIScrollView",
        ["fea-museum-scroll", "flex-grow-class", "align-self-stretch"], r_mscroll_dt, [r_mgrid_el],
    )
    mscroll_dt = copy.deepcopy(tpl_siscroll_dt)
    mscroll_dt["rid"] = r_mscroll_dt
    mscroll_dt["data"]["uxmlAssetId"] = 710279001
    mscroll_dt["data"]["name"] = "fea-museum-scroll"
    mscroll_dt["data"]["name_UxmlAttributeFlags"] = 1
    chb_refs.extend([mscroll_el, mscroll_dt])
    chb_refs.extend(
        make_wrapped_honours_list(
            r_mgrid_el, r_mgrid_dt, r_mscroll_el, 710279002, "fea-museum-grid",
            "fea-museum-grid", "teamcontainer.HistoryHonours.HistoryHonoursList", 12,
        )
    )
    chb_by_rid[1002]["data"]["m_Children"] = [{"rid": r_mscroll_el}]
    objs[PID_CLUB_HONOURS_BLOCK].save_typetree(t_chb)

    # --- VTA 8: ClubHistoryHonourCardRow (Spotlight Alcove + Shelf Pill + Name + Years + Footnotes) ---
    t_chr = trees[PID_CLUB_HONOUR_ROW]
    chr_refs = t_chr["references"]["RefIds"]
    chr_by_rid = {r["rid"]: r for r in chr_refs}
    if "fea-vitrine-card-root" not in chr_by_rid[1001]["data"]["m_Classes"]:
        chr_by_rid[1001]["data"]["m_Classes"].append("fea-vitrine-card-root")
    if "fea-vitrine-card" not in chr_by_rid[1002]["data"]["m_Classes"]:
        chr_by_rid[1002]["data"]["m_Classes"].append("fea-vitrine-card")
    chr_rid = max(r["rid"] for r in chr_refs) + 20
    r_alcove_el, r_alcove_dt = chr_rid, chr_rid + 1
    r_vimg_el, r_vimg_dt = chr_rid + 2, chr_rid + 3
    r_wnum_el, r_wnum_dt = chr_rid + 4, chr_rid + 5
    r_foot_el, r_foot_dt = chr_rid + 6, chr_rid + 7

    # 8A. Wide Spotlight Alcove Bay + Hero 3D Trophy
    chr_refs.extend(
        make_ve_pair(
            r_alcove_el, r_alcove_dt, 1002, 710279101, "fea-alcove-stage",
            ["fea-alcove-stage"], [r_vimg_el], ignore_picking=True,
        )
    )
    vimg_el = make_ve_asset(
        r_vimg_el, r_alcove_el, 710279102, "SI.Bindable.SIImage",
        ["fea-alcove-trophy-img"], r_vimg_dt, [],
    )
    vimg_dt = copy.deepcopy(tpl_siimage)
    vimg_dt["rid"] = r_vimg_dt
    vd = vimg_dt["data"]
    vd["uxmlAssetId"] = 710279102
    vd["name"] = "fea-alcove-trophy-img"
    vd["name_UxmlAttributeFlags"] = 1
    vd["pickingMode"] = 1
    vd["pickingMode_UxmlAttributeFlags"] = 1
    if "source" in vd:
        vd["source"] = {"m_FileID": 0, "m_PathID": 0}
        vd["source_UxmlAttributeFlags"] = 0
    if "scaleMode" in vd:
        vd["scaleMode"] = 2  # Unity ScaleMode.ScaleToFit
        vd["scaleMode_UxmlAttributeFlags"] = 1
    if "ScaleMode" in vd:
        vd["ScaleMode"] = 2
        vd["ScaleMode_UxmlAttributeFlags"] = 1
    if "uv_UxmlAttributeFlags" in vd:
        vd["uv_UxmlAttributeFlags"] = 0
    vd["Binding"] = {
        "m_kind": 2,
        "m_direct": {"Path": {"m_path": ""}, "Nullable": 0},
        "m_visualFunction": {
            "m_target": {"m_guid": "7a35874b5cb0acb4d846df3f46c3a872"},
            "m_inputs": {
                "m_variable": {
                    "m_argumentBytes": build_comp_trophy_image_args("row.Competition", "trophy")
                }
            },
            "m_outputs": {"m_variable": {"m_argumentBytes": []}},
        },
    }
    vd["Binding_UxmlAttributeFlags"] = 1
    chr_refs.extend([vimg_el, vimg_dt])

    # 8B. Clean Championship Count Number (e.g. "23" + localized "Şampiyonluk" inside #Cell1)
    wnum_el = make_ve_asset(
        r_wnum_el, 1037, 710279103, "SI.Bindable.SIText", ["fea-alcove-win-num"], r_wnum_dt, []
    )
    wnum_dt = copy.deepcopy(tpl_sitext)
    wnum_dt["rid"] = r_wnum_dt
    wd = wnum_dt["data"]
    wd["uxmlAssetId"] = 710279103
    wd["name"] = "fea-alcove-win-num"
    wd["name_UxmlAttributeFlags"] = 1
    wd["pickingMode"] = 1
    wd["pickingMode_UxmlAttributeFlags"] = 1
    wd["text"] = ""
    wd["text_UxmlAttributeFlags"] = 0
    wd["TextBinding"] = {
        "m_kind": 1,
        "m_direct": {"Path": {"m_path": "row.Winners.Count"}, "Nullable": 0},
        "m_visualFunction": {
            "m_target": {"m_guid": ""},
            "m_inputs": {"m_variable": {"m_argumentBytes": []}},
            "m_outputs": {"m_variable": {"m_argumentBytes": []}},
        },
    }
    wd["TextBinding_UxmlAttributeFlags"] = 1
    chr_refs.extend([wnum_el, wnum_dt])
    chr_by_rid[1037]["data"]["m_Children"].insert(0, {"rid": r_wnum_el})

    # 8C. Reparent [1027] (Values1 / WinnerYears) out of [1016] directly under Competition Name
    chr_by_rid[1016]["data"]["m_Children"] = [
        c for c in chr_by_rid[1016]["data"]["m_Children"] if c["rid"] != 1027
    ]
    chr_by_rid[1027]["data"]["m_Parent"] = {"rid": 1002}

    # 8D. Wrap [1008] (RunnerUps) and [1009] (ThirdPlaces) side-by-side at bottom of card
    chr_refs.extend(
        make_ve_pair(
            r_foot_el, r_foot_dt, 1002, 710279104, "fea-alcove-footnotes",
            ["fea-alcove-footnotes"], [1008, 1009], ignore_picking=True,
        )
    )
    chr_by_rid[1008]["data"]["m_Parent"] = {"rid": r_foot_el}
    chr_by_rid[1009]["data"]["m_Parent"] = {"rid": r_foot_el}

    # 8E. Compact win count directly below #Comp (hidden in full museum, shown in Club Overview Trophy Room)
    r_ov_cnt_el, r_ov_cnt_dt = chr_rid + 8, chr_rid + 9
    ov_cnt_el = make_ve_asset(
        r_ov_cnt_el, 1002, 710279105, "SI.Bindable.SIText", ["fea-ov-win-count-below"], r_ov_cnt_dt, []
    )
    ov_cnt_dt = copy.deepcopy(tpl_sitext)
    ov_cnt_dt["rid"] = r_ov_cnt_dt
    ovd = ov_cnt_dt["data"]
    ovd["uxmlAssetId"] = 710279105
    ovd["name"] = "fea-ov-win-count-below"
    ovd["name_UxmlAttributeFlags"] = 1
    ovd["pickingMode"] = 1
    ovd["pickingMode_UxmlAttributeFlags"] = 1
    ovd["text"] = ""
    ovd["text_UxmlAttributeFlags"] = 0
    ovd["TextBinding"] = {
        "m_kind": 1,
        "m_direct": {"Path": {"m_path": "row.Winners.Count"}, "Nullable": 0},
        "m_visualFunction": {
            "m_target": {"m_guid": ""},
            "m_inputs": {"m_variable": {"m_argumentBytes": []}},
            "m_outputs": {"m_variable": {"m_argumentBytes": []}},
        },
    }
    ovd["TextBinding_UxmlAttributeFlags"] = 1
    chr_refs.extend([ov_cnt_el, ov_cnt_dt])

    # Final gallery card order: Alcove -> Gold Shelf Pill -> Comp Name -> Compact Ov Count -> Stage -> Years -> Footnotes
    chr_by_rid[1002]["data"]["m_Children"] = [
        {"rid": r_alcove_el},
        {"rid": 1007},
        {"rid": 1004},
        {"rid": r_ov_cnt_el},
        {"rid": 1005},
        {"rid": 1027},
        {"rid": r_foot_el},
    ]
    objs[PID_CLUB_HONOUR_ROW].save_typetree(t_chr)

    # --- VTA 9: ClubSiteBlock (Unified Single-Screen 3-Column Club Overview) ---
    #   Col 1 (Left):   First Team Squad (top) + Tabbed About / Budgets / Finances (bottom)
    #   Col 2 (Center): Kits (Home | Away) + Widescreen Stadium Hero (Name/City + 4-col Telemetry Bar) + Legends/Icons/Favoured
    #   Col 3 (Right):  Trophy Room (4-col horizontal) + Transfer History (Season/Filter + In & Out)
    def clone_subtree_closure(
        target_tree: dict,
        target_refs: list[dict],
        donor_tree: dict,
        root_donor_rid: int,
        new_parent_rid: int,
        next_rid_start: int,
        id_base: int,
    ) -> tuple[int, int, list[dict]]:
        donor_by = {r["rid"]: r for r in donor_tree["references"]["RefIds"]}
        assert root_donor_rid in donor_by, f"Donor rid {root_donor_rid} not found"

        def closure_rids(value) -> list[int]:
            out: list[int] = []
            if isinstance(value, dict):
                for key, item in value.items():
                    if key == "m_Parent":
                        continue
                    if key == "rid" and isinstance(item, int):
                        out.append(item)
                    else:
                        out.extend(closure_rids(item))
            elif isinstance(value, list):
                for item in value:
                    out.extend(closure_rids(item))
            return out

        order: list[int] = []
        seen: set[int] = set()
        stack = [root_donor_rid]
        while stack:
            rid_cur = stack.pop()
            if rid_cur in seen or rid_cur not in donor_by:
                continue
            seen.add(rid_cur)
            order.append(rid_cur)
            stack.extend(closure_rids(donor_by[rid_cur].get("data") or {}))

        cur_rid = next_rid_start
        rid_map: dict[int, int] = {}
        for r_old in order:
            rid_map[r_old] = cur_rid
            cur_rid += 1
        root_new_rid = rid_map[root_donor_rid]

        def rewrite(value, is_root: bool):
            if isinstance(value, dict):
                out = {}
                for key, item in value.items():
                    if key == "rid" and isinstance(item, int):
                        if item in rid_map:
                            out[key] = rid_map[item]
                        elif is_root:
                            out[key] = new_parent_rid
                        else:
                            out[key] = root_new_rid
                    else:
                        out[key] = rewrite(item, is_root)
                return out
            if isinstance(value, list):
                return [rewrite(item, is_root) for item in value]
            return value

        existing_ids: set[int] = set()
        for record in target_refs:
            for key, value in (record.get("data") or {}).items():
                if key in ("m_Id", "uxmlAssetId", "m_ParentId") and isinstance(value, int):
                    existing_ids.add(value)

        id_map: dict[int, int] = {}
        next_elem_id = id_base
        cloned: list[dict] = []
        for r_old in order:
            record = copy.deepcopy(donor_by[r_old])
            record["rid"] = rid_map[r_old]
            data = rewrite(record.get("data") or {}, is_root=(r_old == root_donor_rid))
            if "m_RuleIndex" in data:
                data["m_RuleIndex"] = -1
            for key in ("m_Id", "uxmlAssetId", "m_ParentId"):
                val = data.get(key)
                if isinstance(val, int) and val != 0:
                    if val not in id_map:
                        while next_elem_id in existing_ids:
                            next_elem_id += 1
                        id_map[val] = next_elem_id
                        existing_ids.add(next_elem_id)
                        next_elem_id += 1
                    data[key] = id_map[val]
            record["data"] = data
            cloned.append(record)

        root_rec = next(r for r in cloned if r["rid"] == root_new_rid)
        root_rec["data"]["m_Parent"] = {"rid": new_parent_rid}

        known_usings = {u.get("alias") for u in target_tree.get("m_Usings") or []}
        for using in donor_tree.get("m_Usings") or []:
            alias = using.get("alias")
            if alias and alias not in known_usings:
                target_tree.setdefault("m_Usings", []).append(copy.deepcopy(using))
                known_usings.add(alias)

        return root_new_rid, cur_rid, cloned

    t_csb = trees[PID_CLUB_SITE_BLOCK]
    for alias, guid in (
        ("TransferBudgetTile_2x4", "48b0dd0b142905c4da398216c6cabd2f"),
        ("WageBudgetTile_4x2", "1fb50e85480f6014eb56c07867bcad61"),
        ("ClubFinancesTile_6x8", "5f8d6df43357dad48b235771aa47cf11"),
        ("layout-divider-solid-vertical", "e06a1ab43169d1c44bc53c2c069f44e1"),
    ):
        if not any(u.get("alias") == alias for u in t_csb["m_Usings"]):
            t_csb["m_Usings"].append({
                "alias": alias,
                "path": guid,
                "asset": {"m_FileID": 0, "m_PathID": 0},
            })

    csb_refs = t_csb["references"]["RefIds"]
    csb_by_rid = {r["rid"]: r for r in csb_refs}
    if "fea-club-site-stage" not in csb_by_rid[1005]["data"]["m_Classes"]:
        csb_by_rid[1005]["data"]["m_Classes"].append("fea-club-site-stage")
    if "fea-club-site-remapper" not in csb_by_rid[1008]["data"]["m_Classes"]:
        csb_by_rid[1008]["data"]["m_Classes"].append("fea-club-site-remapper")
    csb_by_rid[1008]["data"]["m_RuleIndex"] = -1

    csb_rid = max(r["rid"] for r in csb_refs) + 20

    def csb_alloc2() -> tuple[int, int]:
        nonlocal csb_rid
        a, b = csb_rid, csb_rid + 1
        csb_rid += 2
        return a, b

    def make_club_tab_button(
        parent_rid: int,
        eid_start: int,
        var_name: str,
        idx_val: int,
        const_path: str,
        tid: int,
        fallback: str,
    ) -> tuple[int, list[dict]]:
        r_set_el, r_set_dt = csb_alloc2()
        r_btn_el, r_btn_dt = csb_alloc2()
        r_lbl_el, r_lbl_dt = csb_alloc2()

        set_el = make_ve_asset(
            r_set_el, parent_rid, eid_start, "SI.Bindable.SIStyleSetter",
            ["fea-club-tab-slot"], r_set_dt, [r_btn_el],
        )
        set_dt = copy.deepcopy(tpl_stylesetter)
        set_dt["rid"] = r_set_dt
        set_dt["data"]["uxmlAssetId"] = eid_start
        set_dt["data"]["name"] = f"fea-tab-set-{var_name}-{idx_val}"
        set_dt["data"]["name_UxmlAttributeFlags"] = 1
        set_dt["data"]["BindFunction"] = {
            "m_target": {"m_guid": "140747f179a528b4b9e2447e9eb7122f"},
            "m_inputs": {
                "m_variable": {
                    "m_argumentBytes": build_int_eq_style_args(var_name, idx_val, "fea-club-tab-active", "")
                }
            },
            "m_outputs": {"m_variable": {"m_argumentBytes": []}},
        }
        set_dt["data"]["BindFunction_UxmlAttributeFlags"] = 1

        btn_el, btn_dt = make_clean_button(
            r_btn_el, r_btn_dt, r_set_el, eid_start + 1,
            f"fea-tab-btn-{var_name}-{idx_val}", ["fea-club-tab-btn"],
            r_lbl_el, build_set_datastore_event(const_path, var_name),
        )
        lbl_el, lbl_dt = make_sitext_tid_pair(
            r_lbl_el, r_lbl_dt, r_btn_el, eid_start + 2, tid, fallback, ["fea-club-tab-lbl"]
        )
        return r_set_el, [set_el, set_dt, btn_el, btn_dt, lbl_el, lbl_dt]

    def make_template_instance(parent_rid: int, eid: int, alias: str, classes: list[str]) -> tuple[int, list[dict]]:
        r_el, r_dt = csb_alloc2()
        el = copy.deepcopy(tpl_tmpl_el)
        el["rid"] = r_el
        el["data"]["m_Id"] = eid
        el["data"]["m_Parent"] = {"rid": parent_rid}
        el["data"]["m_Children"] = []
        el["data"]["m_RuleIndex"] = -1
        el["data"]["m_Classes"] = classes
        el["data"]["m_SerializedData"] = {"rid": r_dt}
        el["data"]["m_TemplateAlias"] = alias
        dt = copy.deepcopy(tpl_tmpl_data)
        dt["rid"] = r_dt
        dt["data"]["uxmlAssetId"] = eid
        dt["data"]["name"] = alias
        dt["data"]["name_UxmlAttributeFlags"] = 1
        dt["data"]["pickingMode"] = 0
        dt["data"]["pickingMode_UxmlAttributeFlags"] = 0
        dt["data"]["templateId"] = alias
        dt["data"]["templateId_UxmlAttributeFlags"] = 1
        return r_el, [el, dt]

    def make_direct_sitext(
        parent_rid: int, eid: int, name: str, classes: list[str], binding_path: str, ignore_picking: bool = True
    ) -> tuple[int, list[dict]]:
        r_el, r_dt = csb_alloc2()
        el = make_ve_asset(r_el, parent_rid, eid, "SI.Bindable.SIText", classes, r_dt, [])
        dt = copy.deepcopy(tpl_sitext)
        dt["rid"] = r_dt
        d = dt["data"]
        d["uxmlAssetId"] = eid
        d["name"] = name
        d["name_UxmlAttributeFlags"] = 1
        d["pickingMode"] = 1 if ignore_picking else 0
        d["pickingMode_UxmlAttributeFlags"] = 1
        d["text"] = ""
        d["text_UxmlAttributeFlags"] = 0
        d["TextBinding"] = {
            "m_kind": 1,
            "m_direct": {"Path": {"m_path": binding_path}, "Nullable": 0},
            "m_visualFunction": {
                "m_target": {"m_guid": ""},
                "m_inputs": {"m_variable": {"m_argumentBytes": []}},
                "m_outputs": {"m_variable": {"m_argumentBytes": []}},
            },
        }
        d["TextBinding_UxmlAttributeFlags"] = 1
        return r_el, [el, dt]

    r_cvars_el, r_cvars_dt = csb_alloc2()
    r_lcol_el, r_lcol_dt = csb_alloc2()
    r_mcol_el, r_mcol_dt = csb_alloc2()
    r_rcol_el, r_rcol_dt = csb_alloc2()
    r_park_el, r_park_dt = csb_alloc2()

    csb_new: list[dict] = []

    # Root BindingVariables hosting fea_about_tab inside [1008]
    cvars_el = make_ve_asset(
        r_cvars_el, 1008, 710279200, "SI.Bindable.BindingVariables",
        ["fea-club-ov-row"], r_cvars_dt, [r_lcol_el, r_mcol_el, r_rcol_el, r_park_el],
    )
    cvars_dt = copy.deepcopy(tpl_vars)
    cvars_dt["rid"] = r_cvars_dt
    cvars_dt["data"]["uxmlAssetId"] = 710279200
    cvars_dt["data"]["name"] = "fea-club-ov-vars"
    cvars_dt["data"]["name_UxmlAttributeFlags"] = 1
    cvars_dt["data"]["ValueVariables"] = [
        {"m_name": "fea_about_tab", "m_scopeValue": {"m_serializedData": "Int|0|(Session,Implicit,{fea_about_tab},{fea_about_tab})"}},
    ]
    cvars_dt["data"]["ValueVariables_UxmlAttributeFlags"] = 1
    csb_new.extend([cvars_el, cvars_dt])

    # Park unused vanilla children cleanly so RefIds has zero orphan/dangling links
    csb_by_rid[1018]["data"]["m_Children"] = [
        c for c in csb_by_rid[1018]["data"]["m_Children"] if c["rid"] != 1032
    ]
    parked_rids = [1017, 1018, 1019, 1021, 1022]
    for prid in parked_rids:
        csb_by_rid[prid]["data"]["m_Parent"] = {"rid": r_park_el}
    csb_new.extend(
        make_ve_pair(
            r_park_el, r_park_dt, r_cvars_el, 710279204, "fea-ov-hidden-park",
            ["fea-ov-hidden-park"], parked_rids, ignore_picking=True,
        )
    )

    # --- Column 1 (Left): First Team Squad (top) + Tabbed About | Budgets | Finances (bottom) ---
    r_lsquad_el, r_lsquad_dt = csb_alloc2()
    r_labout_el, r_labout_dt = csb_alloc2()

    # Reparent vanilla [1016] FirstTeam (title-link [1027] + StreamedTable [1028]) into Top Card
    csb_by_rid[1016]["data"]["m_Parent"] = {"rid": r_lsquad_el}
    csb_by_rid[1016]["data"]["m_RuleIndex"] = -1
    if "fea-club-ov-firstteam" not in csb_by_rid[1016]["data"]["m_Classes"]:
        csb_by_rid[1016]["data"]["m_Classes"].append("fea-club-ov-firstteam")
    csb_by_rid[1028]["data"]["m_RuleIndex"] = -1
    if "fea-club-ov-squad-table" not in csb_by_rid[1028]["data"]["m_Classes"]:
        csb_by_rid[1028]["data"]["m_Classes"].append("fea-club-ov-squad-table")
    csb_new.extend(
        make_ve_pair(
            r_lsquad_el, r_lsquad_dt, r_lcol_el, 710279210, "fea-club-ov-squad-card",
            ["fea-club-ov-card", "fea-club-ov-squad-card"], [1016],
        )
    )

    # Bottom Card: About | Budgets | Finances
    r_atabs_el, r_atabs_dt = csb_alloc2()
    r_asw_el, r_asw_dt = csb_alloc2()
    r_at0, at0_nodes = make_club_tab_button(r_atabs_el, 710279220, "fea_about_tab", 0, "const.Zero", 45259, "About")
    r_at1, at1_nodes = make_club_tab_button(r_atabs_el, 710279225, "fea_about_tab", 1, "const.One", 6748, "Budgets")
    r_at2, at2_nodes = make_club_tab_button(r_atabs_el, 710279230, "fea_about_tab", 2, "const.Two", 41700, "Finances")
    csb_new.extend(
        make_ve_pair(
            r_atabs_el, r_atabs_dt, r_labout_el, 710279219, "fea-club-about-tabs",
            ["fea-club-tab-bar", "fea-club-tab-bar-about"], [r_at0, r_at1, r_at2],
        )
    )
    csb_new.extend(at0_nodes + at1_nodes + at2_nodes)

    # Pane 0: Reparent vanilla [1032] SIScrollView (About text + FMLineChart LeagueHistory + ClubHonours)
    csb_by_rid[1032]["data"]["m_Parent"] = {"rid": r_asw_el}
    csb_by_rid[1032]["data"]["m_RuleIndex"] = -1
    for cls_nm in ("fea-club-tab-pane", "fea-club-about-scroll"):
        if cls_nm not in csb_by_rid[1032]["data"]["m_Classes"]:
            csb_by_rid[1032]["data"]["m_Classes"].append(cls_nm)

    # Pane 1: Budgets (TransferBudgetTile_2x4 + WageBudgetTile_4x2)
    r_bud_pane_el, r_bud_pane_dt = csb_alloc2()
    r_tb_tile_el, tb_tile_nodes = make_template_instance(
        r_bud_pane_el, 710279241, "TransferBudgetTile_2x4", ["fea-budget-subtile"]
    )
    r_wb_tile_el, wb_tile_nodes = make_template_instance(
        r_bud_pane_el, 710279242, "WageBudgetTile_4x2", ["fea-budget-subtile"]
    )
    csb_new.extend(
        make_ve_pair(
            r_bud_pane_el, r_bud_pane_dt, r_asw_el, 710279240, "fea-club-budgets-pane",
            ["fea-club-tab-pane", "fea-club-budgets-pane"], [r_tb_tile_el, r_wb_tile_el],
        )
    )
    csb_new.extend(tb_tile_nodes + wb_tile_nodes)

    # Pane 2: Finances (ClubFinancesTile_6x8)
    r_fin_tile_el, fin_tile_nodes = make_template_instance(
        r_asw_el, 710279245, "ClubFinancesTile_6x8", ["fea-club-tab-pane", "fea-finances-subtile"]
    )
    csb_new.extend(fin_tile_nodes)

    asw_el = make_ve_asset(
        r_asw_el, r_labout_el, 710279246, "SI.Bindable.BindableSwitchElement",
        ["fea-club-tab-body"], r_asw_dt, [1032, r_bud_pane_el, r_fin_tile_el],
    )
    asw_dt = copy.deepcopy(tpl_switch)
    asw_dt["rid"] = r_asw_dt
    asw_dt["data"]["uxmlAssetId"] = 710279246
    asw_dt["data"]["name"] = "fea-club-about-switch"
    asw_dt["data"]["name_UxmlAttributeFlags"] = 1
    asw_dt["data"]["AlwaysInstantiate"] = 0
    asw_dt["data"]["VisibilityType"] = 0
    asw_dt["data"]["BindDirectAsMask"] = 0
    asw_dt["data"]["InvertDirectBinding"] = 0
    asw_dt["data"]["Binding"] = {
        "m_kind": 1,
        "m_direct": {"Path": {"m_path": "fea_about_tab"}, "Nullable": 0},
        "m_visualFunction": {
            "m_target": {"m_guid": ""},
            "m_inputs": {"m_variable": {"m_argumentBytes": []}},
            "m_outputs": {"m_variable": {"m_argumentBytes": []}},
        },
    }
    asw_dt["data"]["Binding_UxmlAttributeFlags"] = 1
    csb_new.extend([asw_el, asw_dt])
    csb_new.extend(
        make_ve_pair(
            r_labout_el, r_labout_dt, r_lcol_el, 710279215, "fea-club-ov-about-card",
            ["fea-club-ov-card", "fea-club-ov-about-card"], [r_atabs_el, r_asw_el],
        )
    )
    csb_new.extend(
        make_ve_pair(
            r_lcol_el, r_lcol_dt, r_cvars_el, 710279201, "fea-club-ov-left",
            ["fea-club-ov-left"], [r_lsquad_el, r_labout_el],
        )
    )

    # --- Column 2 (Center): Kits (Home | Away) + Widescreen Stadium Hero + Legends/Icons/Favoured ---
    r_mkits_el, r_mkits_dt = csb_alloc2()
    r_ktitle_el, r_ktitle_dt = csb_alloc2()
    r_krow_el, r_krow_dt = csb_alloc2()
    r_kdiv_el, r_kdiv_dt = csb_alloc2()
    r_kdiv2_el, r_kdiv2_dt = csb_alloc2()

    ktitle_el, ktitle_dt = make_sitext_tid_pair(
        r_ktitle_el, r_ktitle_dt, r_mkits_el, 710279261, 30819, "Kits", ["fea-club-ov-section-title"]
    )
    csb_new.extend([ktitle_el, ktitle_dt])

    donor_kits = donor_trees[PID_DONOR_KIT_DETAILS]
    donor_kits_by_rid = {r["rid"]: r for r in donor_kits["references"]["RefIds"] if r.get("data")}
    r_khome_el, csb_rid, khome_cloned = clone_subtree_closure(
        t_csb, csb_refs, donor_kits, 1011, r_krow_el, csb_rid, 710279500
    )
    next(r for r in khome_cloned if r["rid"] == r_khome_el)["data"]["m_Classes"].append("fea-kit-unit")
    r_kaway_el, csb_rid, kaway_cloned = clone_subtree_closure(
        t_csb, csb_refs, donor_kits, 1012, r_krow_el, csb_rid, 710279540
    )
    next(r for r in kaway_cloned if r["rid"] == r_kaway_el)["data"]["m_Classes"].append("fea-kit-unit")
    r_kthird_el, csb_rid, kthird_cloned = clone_subtree_closure(
        t_csb, csb_refs, donor_kits, 1014, r_krow_el, csb_rid, 710279570
    )
    next(r for r in kthird_cloned if r["rid"] == r_kthird_el)["data"]["m_Classes"].append("fea-kit-unit")

    csb_new.extend(
        make_ve_pair(
            r_kdiv_el, r_kdiv_dt, r_krow_el, 710279263, "fea-kits-divider",
            ["fea-kits-divider"], [], ignore_picking=True,
        )
    )
    # Second divider mirrors r_kdiv_el styling (.fea-kits-divider) and binds donor_kits rid=1025
    # (SIVisible on team.KitThird) so clubs without a 3rd kit auto-hide the trailing divider.
    kdiv2_el = make_ve_asset(
        r_kdiv2_el, r_krow_el, 710279264, "SI.Bindable.SIVisible", ["fea-kits-divider"], r_kdiv2_dt, []
    )
    kdiv2_dt = copy.deepcopy(donor_kits_by_rid[1025])
    kdiv2_dt["rid"] = r_kdiv2_dt
    kdiv2_dt["data"]["uxmlAssetId"] = 710279264
    kdiv2_dt["data"]["name"] = "fea-kits-divider-2"
    kdiv2_dt["data"]["name_UxmlAttributeFlags"] = 1
    kdiv2_dt["data"]["pickingMode"] = 1
    kdiv2_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
    csb_new.extend([kdiv2_el, kdiv2_dt])

    csb_new.extend(khome_cloned + kaway_cloned + kthird_cloned)
    csb_new.extend(
        make_ve_pair(
            r_krow_el, r_krow_dt, r_mkits_el, 710279262, "fea-kits-row",
            ["fea-kits-row"], [r_khome_el, r_kdiv_el, r_kaway_el, r_kdiv2_el, r_kthird_el],
        )
    )
    csb_new.extend(
        make_ve_pair(
            r_mkits_el, r_mkits_dt, r_mcol_el, 710279260, "fea-club-ov-kits-card",
            ["fea-club-ov-card", "fea-club-ov-kits-card"], [r_ktitle_el, r_krow_el],
        )
    )

    # Middle Unified Widescreen Stadium Showcase (clean cinema card, ZERO TV bezel)
    r_mstad_el, r_mstad_dt = csb_alloc2()
    r_sph_el, r_sph_dt = csb_alloc2()
    r_stop_el, r_stop_dt = csb_alloc2()
    r_sbot_el, r_sbot_dt = csb_alloc2()

    sph_el = make_ve_asset(
        r_sph_el, r_mstad_el, 710279271, "SI.Bindable.SIImage", ["fea-ov-stadium-photo"], r_sph_dt, []
    )
    sph_dt = copy.deepcopy(tpl_siimage)
    sph_dt["rid"] = r_sph_dt
    sd_ph = sph_dt["data"]
    sd_ph["uxmlAssetId"] = 710279271
    sd_ph["name"] = "fea-ov-stadium-photo"
    sd_ph["name_UxmlAttributeFlags"] = 1
    sd_ph["pickingMode"] = 1
    sd_ph["pickingMode_UxmlAttributeFlags"] = 1
    if "source" in sd_ph:
        sd_ph["source"] = {"m_FileID": 0, "m_PathID": 0}
        sd_ph["source_UxmlAttributeFlags"] = 0
    if "scaleMode" in sd_ph:
        sd_ph["scaleMode"] = 1
        sd_ph["scaleMode_UxmlAttributeFlags"] = 1
    if "ScaleMode" in sd_ph:
        sd_ph["ScaleMode"] = 1
        sd_ph["ScaleMode_UxmlAttributeFlags"] = 1
    if "uv_UxmlAttributeFlags" in sd_ph:
        sd_ph["uv_UxmlAttributeFlags"] = 0
    sd_ph["Binding"] = {
        "m_kind": 2,
        "m_direct": {"Path": {"m_path": ""}, "Nullable": 0},
        "m_visualFunction": {
            "m_target": {"m_guid": "6579775e848422d42a8a5ab277ded932"},
            "m_inputs": {"m_variable": {"m_argumentBytes": build_dyn_kit_image_args("team.KitHome", 6, "fea-stadium", False)}},
            "m_outputs": {"m_variable": {"m_argumentBytes": []}},
        },
    }
    sd_ph["Binding_UxmlAttributeFlags"] = 1
    csb_new.extend([sph_el, sph_dt])

    r_sname_el, sname_nodes = make_direct_sitext(
        r_stop_el, 710279273, "fea-ov-stadium-title", ["fea-ov-stadium-title"], "team.Stadium.Name"
    )
    r_scity_el, scity_nodes = make_direct_sitext(
        r_stop_el, 710279274, "fea-ov-stadium-city", ["fea-ov-stadium-city"], "team.Stadium.City.Name"
    )
    csb_new.extend(sname_nodes + scity_nodes)
    csb_new.extend(
        make_ve_pair(
            r_stop_el, r_stop_dt, r_mstad_el, 710279272, "fea-ov-stadium-top-scrim",
            ["fea-ov-stadium-top-scrim"], [r_sname_el, r_scity_el], ignore_picking=True,
        )
    )

    # Bottom 4-Column Frosted Telemetry Bar: Capacity | Surface | Pitch Condition | Year Built
    donor_cp_by = {r["rid"]: r for r in donor_trees[PID_DONOR_CLUB_PROFILE]["references"]["RefIds"]}
    r_c1_el, r_c1_dt = csb_alloc2()
    r_c1l_el, r_c1l_dt = csb_alloc2()
    c1l_el, c1l_dt = make_sitext_tid_pair(r_c1l_el, r_c1l_dt, r_c1_el, 710279281, 28534, "Capacity", ["fea-ov-stat-lbl"])
    r_c1v_el, c1v_nodes = make_direct_sitext(
        r_c1_el, 710279282, "fea-ov-cap-val", ["fea-ov-stat-val"], "Club.MainTeam.Stadium.TotalCapacity"
    )
    csb_new.extend([c1l_el, c1l_dt] + c1v_nodes)
    csb_new.extend(
        make_ve_pair(
            r_c1_el, r_c1_dt, r_sbot_el, 710279280, "fea-ov-stat-cap",
            ["fea-ov-stat-cell"], [r_c1l_el, r_c1v_el], ignore_picking=True,
        )
    )

    r_sep1_el, r_sep1_dt = csb_alloc2()
    csb_new.extend(make_ve_pair(r_sep1_el, r_sep1_dt, r_sbot_el, 710279283, "fea-ov-sep-1", ["fea-ov-stat-sep"], [], ignore_picking=True))

    r_c2_el, r_c2_dt = csb_alloc2()
    r_c2l_el, r_c2l_dt = csb_alloc2()
    r_c2v_el, r_c2v_dt = csb_alloc2()
    c2l_el, c2l_dt = make_sitext_tid_pair(r_c2l_el, r_c2l_dt, r_c2_el, 710279285, 11055, "Surface", ["fea-ov-stat-lbl"])
    c2v_el = make_ve_asset(r_c2v_el, r_c2_el, 710279286, "SI.Bindable.SIText", ["fea-ov-stat-val"], r_c2v_dt, [])
    c2v_dt = copy.deepcopy(donor_cp_by[1166])
    c2v_dt["rid"] = r_c2v_dt
    c2v_dt["data"]["uxmlAssetId"] = 710279286
    c2v_dt["data"]["name"] = "fea-ov-surf-val"
    c2v_dt["data"]["name_UxmlAttributeFlags"] = 1
    c2v_dt["data"]["pickingMode"] = 1
    c2v_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
    csb_new.extend([c2l_el, c2l_dt, c2v_el, c2v_dt])
    csb_new.extend(
        make_ve_pair(
            r_c2_el, r_c2_dt, r_sbot_el, 710279284, "fea-ov-stat-surf",
            ["fea-ov-stat-cell"], [r_c2l_el, r_c2v_el], ignore_picking=True,
        )
    )

    r_sep2_el, r_sep2_dt = csb_alloc2()
    csb_new.extend(make_ve_pair(r_sep2_el, r_sep2_dt, r_sbot_el, 710279287, "fea-ov-sep-2", ["fea-ov-stat-sep"], [], ignore_picking=True))

    r_c3_el, r_c3_dt = csb_alloc2()
    r_c3l_el, r_c3l_dt = csb_alloc2()
    r_c3p_el, r_c3p_dt = csb_alloc2()
    r_c3v_el, r_c3v_dt = csb_alloc2()
    c3l_el, c3l_dt = make_sitext_tid_pair(r_c3l_el, r_c3l_dt, r_c3_el, 710279289, 41917, "Pitch Condition", ["fea-ov-stat-lbl"])
    c3v_el = make_ve_asset(r_c3v_el, r_c3p_el, 710279291, "SI.Bindable.SIText", ["fea-ov-cond-val"], r_c3v_dt, [])
    c3v_dt = copy.deepcopy(donor_cp_by[1168])
    c3v_dt["rid"] = r_c3v_dt
    c3v_dt["data"]["uxmlAssetId"] = 710279291
    c3v_dt["data"]["name"] = "fea-ov-cond-val"
    c3v_dt["data"]["name_UxmlAttributeFlags"] = 1
    c3v_dt["data"]["pickingMode"] = 1
    c3v_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
    csb_new.extend([c3l_el, c3l_dt, c3v_el, c3v_dt])
    csb_new.extend(
        make_ve_pair(
            r_c3p_el, r_c3p_dt, r_c3_el, 710279290, "fea-ov-cond-pill",
            ["fea-ov-cond-pill"], [r_c3v_el], ignore_picking=True,
        )
    )
    csb_new.extend(
        make_ve_pair(
            r_c3_el, r_c3_dt, r_sbot_el, 710279288, "fea-ov-stat-cond",
            ["fea-ov-stat-cell"], [r_c3l_el, r_c3p_el], ignore_picking=True,
        )
    )

    r_sep3_el, r_sep3_dt = csb_alloc2()
    csb_new.extend(make_ve_pair(r_sep3_el, r_sep3_dt, r_sbot_el, 710279292, "fea-ov-sep-3", ["fea-ov-stat-sep"], [], ignore_picking=True))

    r_c4_el, r_c4_dt = csb_alloc2()
    r_c4l_el, r_c4l_dt = csb_alloc2()
    c4l_el, c4l_dt = make_sitext_tid_pair(r_c4l_el, r_c4l_dt, r_c4_el, 710279294, 10138, "Year Built", ["fea-ov-stat-lbl"])
    r_c4v_el, c4v_nodes = make_direct_sitext(
        r_c4_el, 710279295, "fea-ov-built-val", ["fea-ov-stat-val"], "Club.MainTeam.Stadium.YearBuilt"
    )
    csb_new.extend([c4l_el, c4l_dt] + c4v_nodes)
    csb_new.extend(
        make_ve_pair(
            r_c4_el, r_c4_dt, r_sbot_el, 710279293, "fea-ov-stat-built",
            ["fea-ov-stat-cell"], [r_c4l_el, r_c4v_el], ignore_picking=True,
        )
    )

    csb_new.extend(
        make_ve_pair(
            r_sbot_el, r_sbot_dt, r_mstad_el, 710279275, "fea-ov-stadium-stats-bar",
            ["fea-ov-stadium-stats-bar"],
            [r_c1_el, r_sep1_el, r_c2_el, r_sep2_el, r_c3_el, r_sep3_el, r_c4_el],
            ignore_picking=True,
        )
    )
    csb_new.extend(
        make_ve_pair(
            r_mstad_el, r_mstad_dt, r_mcol_el, 710279270, "fea-club-ov-stadium-hero",
            ["fea-club-ov-stadium-hero"], [r_sph_el, r_stop_el, r_sbot_el],
        )
    )

    # Bottom Legends | Icons | Favoured Personnel Strip
    r_mleg_el, r_mleg_dt = csb_alloc2()
    r_leg_cloned_el, csb_rid, leg_cloned = clone_subtree_closure(
        t_csb, csb_refs, donor_trees[PID_DONOR_CLUB_LEGENDS], 1006, r_mleg_el, csb_rid, 710279600
    )
    next(r for r in leg_cloned if r["rid"] == r_leg_cloned_el)["data"]["m_Classes"].append("fea-ov-legends-row")
    csb_new.extend(leg_cloned)
    csb_new.extend(
        make_ve_pair(
            r_mleg_el, r_mleg_dt, r_mcol_el, 710279298, "fea-club-ov-legends-strip",
            ["fea-club-ov-card", "fea-club-ov-legends-strip"], [r_leg_cloned_el],
        )
    )
    csb_new.extend(
        make_ve_pair(
            r_mcol_el, r_mcol_dt, r_cvars_el, 710279202, "fea-club-ov-center",
            ["fea-club-ov-center"], [r_mkits_el, r_mstad_el, r_mleg_el],
        )
    )

    # --- Column 3 (Right): Trophy Room (4-col horizontal) + Transfer History (bottom) ---
    r_rtroph_el, r_rtroph_dt = csb_alloc2()
    r_ttitle_el, r_ttitle_dt = csb_alloc2()
    r_tscr_el, r_tscr_dt = csb_alloc2()
    r_tgrid_el, r_tgrid_dt = csb_alloc2()
    r_rtrans_el, r_rtrans_dt = csb_alloc2()

    ttitle_el, ttitle_dt = make_sitext_tid_pair(
        r_ttitle_el, r_ttitle_dt, r_rtroph_el, 710279311, 28083, "Trophy Room", ["fea-club-ov-section-title"]
    )
    tscr_el = make_ve_asset(
        r_tscr_el, r_rtroph_el, 710279312, "SI.UI.SIScrollView",
        ["fea-ov-trophy-scroll", "flex-grow-class", "align-self-stretch"], r_tscr_dt, [r_tgrid_el],
    )
    tscr_dt = copy.deepcopy(tpl_siscroll_dt)
    tscr_dt["rid"] = r_tscr_dt
    tscr_dt["data"]["uxmlAssetId"] = 710279312
    tscr_dt["data"]["name"] = "fea-ov-trophy-scroll"
    tscr_dt["data"]["name_UxmlAttributeFlags"] = 1
    csb_new.extend([ttitle_el, ttitle_dt, tscr_el, tscr_dt])
    csb_new.extend(
        make_wrapped_honours_list(
            r_tgrid_el, r_tgrid_dt, r_tscr_el, 710279313, "fea-ov-trophy-grid",
            "fea-ov-trophy-grid", "club.HistoryHonours.HistoryHonoursList", 4,
        )
    )
    csb_new.extend(
        make_ve_pair(
            r_rtroph_el, r_rtroph_dt, r_rcol_el, 710279310, "fea-club-ov-trophies-card",
            ["fea-club-ov-card", "fea-club-ov-trophies-card"], [r_ttitle_el, r_tscr_el],
        )
    )

    # Reparent vanilla [1020] TransferHistory into Bottom Right Card
    csb_by_rid[1020]["data"]["m_Parent"] = {"rid": r_rtrans_el}
    csb_by_rid[1020]["data"]["m_RuleIndex"] = -1
    if "fea-club-ov-transfers" not in csb_by_rid[1020]["data"]["m_Classes"]:
        csb_by_rid[1020]["data"]["m_Classes"].append("fea-club-ov-transfers")
    csb_new.extend(
        make_ve_pair(
            r_rtrans_el, r_rtrans_dt, r_rcol_el, 710279320, "fea-club-ov-transfers-card",
            ["fea-club-ov-card", "fea-club-ov-transfers-card"], [1020],
        )
    )
    csb_new.extend(
        make_ve_pair(
            r_rcol_el, r_rcol_dt, r_cvars_el, 710279203, "fea-club-ov-right",
            ["fea-club-ov-right"], [r_rtroph_el, r_rtrans_el],
        )
    )

    # Replace [1008] children with our 3-column BindingVariables layout
    csb_by_rid[1008]["data"]["m_Children"] = [{"rid": r_cvars_el}]
    csb_refs.extend(csb_new)
    csb_refs.sort(key=lambda r: r["rid"])
    validate_vta_refids(t_csb, "ClubSiteBlock(pre-save)")
    objs[PID_CLUB_SITE_BLOCK].save_typetree(t_csb)

    # --- VTA 10: ClubFacilitiesStadiumBlock (3D Framed Live Club Stadium Showcase) ---
    t_cfs = trees[PID_CLUB_FAC_STADIUM]
    cfs_refs = t_cfs["references"]["RefIds"]
    cfs_by_rid = {r["rid"]: r for r in cfs_refs}
    if "fea-fac-stadium-root" not in cfs_by_rid[1012]["data"]["m_Classes"]:
        cfs_by_rid[1012]["data"]["m_Classes"].append("fea-fac-stadium-root")
    cfs_rid = max(r["rid"] for r in cfs_refs) + 20
    r_fstad_el, _, fstad_nodes = make_stadium_3d_frame_nodes(
        parent_rid=1012,
        rid_start=cfs_rid,
        id_base=710279400,
        stage_cls="fea-fac-stadium-stage",
        team_ref_path="team.KitHome",
        kit_type="fea-stadium",
        name_path="selectedstadium.Name",
        show_facilities=True,
    )
    cfs_refs.extend(fstad_nodes)
    fac_kids = cfs_by_rid[1012]["data"]["m_Children"]
    cm_idx = next(i for i, c in enumerate(fac_kids) if c["rid"] == 1016)
    fac_kids.insert(cm_idx, {"rid": r_fstad_el})
    objs[PID_CLUB_FAC_STADIUM].save_typetree(t_cfs)

    # =========================================================================
    # 3b. FormationPositionFilled (Match Screen Formation IP / OOP panels)
    #     Replaces the 2D FMTacticsShirt kit child inside `Shirt` (rid=1015)
    #     with a centered PersonPicture bound to Position.MatchPlayer.Person
    #     (already exposed by BindingRemapperComponent rid=1013).
    #     Keeps SwappedWingsVisible, GoalIcon, SubbedOn, Rating & NameBlock intact.
    # =========================================================================
    t_fpf = trees[PID_FORMATION_POS_FILLED]
    if not any(u.get("alias") == "PersonPicture" for u in t_fpf.get("m_Usings") or []):
        t_fpf.setdefault("m_Usings", []).append({
            "alias": "PersonPicture",
            "path": "a3126e03e5bea6348ba86f23b5c5d7de",
            "asset": {"m_FileID": 0, "m_PathID": 0},
        })
    fpf_refs = t_fpf["references"]["RefIds"]
    fpf_by_rid = {r["rid"]: r for r in fpf_refs}
    fpf_shirt_el = None
    for r in fpf_refs:
        if (r.get("type") or {}).get("class") != "VisualElementAsset":
            continue
        sd = (r.get("data") or {}).get("m_SerializedData") or {}
        dt = fpf_by_rid.get(sd.get("rid"))
        if dt is not None and (dt.get("data") or {}).get("name") == "Shirt":
            fpf_shirt_el = r
            break
    assert fpf_shirt_el is not None, "Shirt element not found in FormationPositionFilled"

    fpf_shirt_el["data"]["m_RuleIndex"] = -1
    for cls_name in ("fea-formation-face-slot", "fea-formation-face-slot-compact", "fea-strip-face-slot"):
        if cls_name not in fpf_shirt_el["data"]["m_Classes"]:
            fpf_shirt_el["data"]["m_Classes"].append(cls_name)

    fpf_kit_child_rid = None
    for c in fpf_shirt_el["data"]["m_Children"]:
        c_rec = fpf_by_rid.get(c["rid"])
        if not c_rec:
            continue
        for gc in (c_rec.get("data") or {}).get("m_Children") or []:
            gc_rec = fpf_by_rid.get(gc["rid"])
            gc_sd = fpf_by_rid.get(((gc_rec or {}).get("data") or {}).get("m_SerializedData", {}).get("rid"))
            if gc_sd and "FMTacticsShirt" in (gc_sd.get("type") or {}).get("class", ""):
                fpf_kit_child_rid = c["rid"]
                break
        if fpf_kit_child_rid is not None:
            break
    assert fpf_kit_child_rid is not None, "FMTacticsShirt wrapper not found in FormationPositionFilled"
    fpf_kit_rec = fpf_by_rid[fpf_kit_child_rid]
    if "fea-strip-kit" not in fpf_kit_rec["data"]["m_Classes"]:
        fpf_kit_rec["data"]["m_Classes"].append("fea-strip-kit")

    fpf_next_rid = max(r["rid"] for r in fpf_refs) + 20
    r_fpf_rem_el, r_fpf_rem_dt = fpf_next_rid, fpf_next_rid + 1
    r_fpf_pic_el, r_fpf_pic_dt = fpf_next_rid + 2, fpf_next_rid + 3
    fpf_id_base = 710279800

    fpf_rem_el = make_ve_asset(
        r_fpf_rem_el,
        fpf_shirt_el["rid"],
        fpf_id_base,
        "SI.Bindable.BindingRemapper",
        ["fea-formation-face-wrap"],
        r_fpf_rem_dt,
        [r_fpf_pic_el],
    )
    fpf_rem_dt = copy.deepcopy(tpl_remapper)
    fpf_rem_dt["rid"] = r_fpf_rem_dt
    fpf_rem_dt["data"]["uxmlAssetId"] = fpf_id_base
    fpf_rem_dt["data"]["name"] = "fea-formation-face-wrap"
    fpf_rem_dt["data"]["name_UxmlAttributeFlags"] = 1
    fpf_rem_dt["data"]["pickingMode"] = 1
    fpf_rem_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
    fpf_rem_dt["data"]["Mappings"] = [{
        "m_serialisedType": 0,
        "from": "person",
        "to": {"m_path": "Position.MatchPlayer.Person"},
        "type": {"id": 1145176065},
    }]
    fpf_rem_dt["data"]["Mappings_UxmlAttributeFlags"] = 1

    fpf_pic_el = copy.deepcopy(tpl_tmpl_el)
    fpf_pic_el["rid"] = r_fpf_pic_el
    fpf_pic_el["data"]["m_Id"] = fpf_id_base + 1
    fpf_pic_el["data"]["m_Parent"] = {"rid": r_fpf_rem_el}
    fpf_pic_el["data"]["m_Children"] = []
    fpf_pic_el["data"]["m_RuleIndex"] = -1
    fpf_pic_el["data"]["m_Classes"] = ["fea-formation-face-portrait", "fea-strip-face"]
    fpf_pic_el["data"]["m_SerializedData"] = {"rid": r_fpf_pic_dt}
    fpf_pic_el["data"]["m_TemplateAlias"] = "PersonPicture"
    fpf_pic_dt = copy.deepcopy(tpl_tmpl_data)
    fpf_pic_dt["rid"] = r_fpf_pic_dt
    fpf_pic_dt["data"]["uxmlAssetId"] = fpf_id_base + 1
    fpf_pic_dt["data"]["name"] = "fea-formation-face-portrait"
    fpf_pic_dt["data"]["name_UxmlAttributeFlags"] = 1
    fpf_pic_dt["data"]["pickingMode"] = 1
    fpf_pic_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
    fpf_pic_dt["data"]["templateId"] = "PersonPicture"
    fpf_pic_dt["data"]["templateId_UxmlAttributeFlags"] = 1

    fpf_refs.extend([fpf_rem_el, fpf_rem_dt, fpf_pic_el, fpf_pic_dt])
    fpf_shirt_kids = fpf_shirt_el["data"]["m_Children"]
    k_idx = next(i for i, c in enumerate(fpf_shirt_kids) if c["rid"] == fpf_kit_child_rid)
    fpf_shirt_kids[k_idx] = {"rid": r_fpf_rem_el}
    objs[PID_FORMATION_POS_FILLED].save_typetree(t_fpf)

    # =========================================================================
    # 3c. MatchTacticsPositionFilledMedium (PitchTile_4x4 Formation IP / OOP)
    #     Replaces GK/Outfield ShirtImage branches inside ShirtAspectRatioFitter
    #     with a centered PersonPicture bound to Position.MatchPlayer.Person.
    # =========================================================================
    t_mtp = trees[PID_MATCH_TACTICS_POS_MED]
    if not any(u.get("alias") == "PersonPicture" for u in t_mtp.get("m_Usings") or []):
        t_mtp.setdefault("m_Usings", []).append({
            "alias": "PersonPicture",
            "path": "a3126e03e5bea6348ba86f23b5c5d7de",
            "asset": {"m_FileID": 0, "m_PathID": 0},
        })
    mtp_refs = t_mtp["references"]["RefIds"]
    mtp_by_rid = {r["rid"]: r for r in mtp_refs}
    mtp_shirt_el = None
    for r in mtp_refs:
        if (r.get("type") or {}).get("class") != "VisualElementAsset":
            continue
        sd = (r.get("data") or {}).get("m_SerializedData") or {}
        dt = mtp_by_rid.get(sd.get("rid"))
        if dt is not None and (dt.get("data") or {}).get("name") == "ShirtAspectRatioFitter":
            mtp_shirt_el = r
            break
    assert mtp_shirt_el is not None, "ShirtAspectRatioFitter not found in MatchTacticsPositionFilledMedium"

    mtp_shirt_el["data"]["m_RuleIndex"] = -1
    for cls_name in ("fea-formation-face-slot", "fea-formation-face-slot-tile"):
        if cls_name not in mtp_shirt_el["data"]["m_Classes"]:
            mtp_shirt_el["data"]["m_Classes"].append(cls_name)

    mtp_next_rid = max(r["rid"] for r in mtp_refs) + 20
    r_mtp_rem_el, r_mtp_rem_dt = mtp_next_rid, mtp_next_rid + 1
    r_mtp_pic_el, r_mtp_pic_dt = mtp_next_rid + 2, mtp_next_rid + 3
    mtp_id_base = 710279850

    mtp_rem_el = make_ve_asset(
        r_mtp_rem_el,
        mtp_shirt_el["rid"],
        mtp_id_base,
        "SI.Bindable.BindingRemapper",
        ["fea-formation-face-wrap"],
        r_mtp_rem_dt,
        [r_mtp_pic_el],
    )
    mtp_rem_dt = copy.deepcopy(tpl_remapper)
    mtp_rem_dt["rid"] = r_mtp_rem_dt
    mtp_rem_dt["data"]["uxmlAssetId"] = mtp_id_base
    mtp_rem_dt["data"]["name"] = "fea-formation-face-wrap"
    mtp_rem_dt["data"]["name_UxmlAttributeFlags"] = 1
    mtp_rem_dt["data"]["pickingMode"] = 1
    mtp_rem_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
    mtp_rem_dt["data"]["Mappings"] = [{
        "m_serialisedType": 0,
        "from": "person",
        "to": {"m_path": "Position.MatchPlayer.Person"},
        "type": {"id": 1145176065},
    }]
    mtp_rem_dt["data"]["Mappings_UxmlAttributeFlags"] = 1

    mtp_pic_el = copy.deepcopy(tpl_tmpl_el)
    mtp_pic_el["rid"] = r_mtp_pic_el
    mtp_pic_el["data"]["m_Id"] = mtp_id_base + 1
    mtp_pic_el["data"]["m_Parent"] = {"rid": r_mtp_rem_el}
    mtp_pic_el["data"]["m_Children"] = []
    mtp_pic_el["data"]["m_RuleIndex"] = -1
    mtp_pic_el["data"]["m_Classes"] = ["fea-formation-face-portrait"]
    mtp_pic_el["data"]["m_SerializedData"] = {"rid": r_mtp_pic_dt}
    mtp_pic_el["data"]["m_TemplateAlias"] = "PersonPicture"
    mtp_pic_dt = copy.deepcopy(tpl_tmpl_data)
    mtp_pic_dt["rid"] = r_mtp_pic_dt
    mtp_pic_dt["data"]["uxmlAssetId"] = mtp_id_base + 1
    mtp_pic_dt["data"]["name"] = "fea-formation-face-portrait"
    mtp_pic_dt["data"]["name_UxmlAttributeFlags"] = 1
    mtp_pic_dt["data"]["pickingMode"] = 1
    mtp_pic_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
    mtp_pic_dt["data"]["templateId"] = "PersonPicture"
    mtp_pic_dt["data"]["templateId_UxmlAttributeFlags"] = 1

    # --- v0.2.8: compact caption capsule (role + surname) under the face ---
    # The root BindingRootComponent declares the `position` parameter. The
    # role abbreviation binding (GUID f97abdf5... + `roledata` scope) is only
    # valid when `position` is TacticsPositionMatchInformation (944924722).
    mtp_root_data = next(
        (
            r
            for r in mtp_refs
            if (r.get("type") or {}).get("class") == "BindingRootComponent/UxmlSerializedData"
        ),
        None,
    )
    assert mtp_root_data is not None, "BindingRootComponent data not found in MatchTacticsPositionFilledMedium"
    mtp_position_type = None
    for param in mtp_root_data["data"].get("Parameters") or []:
        if param.get("name") == "position":
            mtp_position_type = (param.get("type") or {}).get("id")
            break
    assert mtp_position_type is not None, "position parameter not found in MatchTacticsPositionFilledMedium"
    add_mtp_role = mtp_position_type == 944924722
    print(
        f"[INFO] MatchTacticsPositionFilledMedium position type id={mtp_position_type} "
        f"role_caption={add_mtp_role}"
    )

    r_mtp_cap_el, r_mtp_cap_dt = mtp_next_rid + 4, mtp_next_rid + 5
    r_mtp_role_el, r_mtp_role_dt = mtp_next_rid + 6, mtp_next_rid + 7
    r_mtp_sur_el, r_mtp_sur_dt = mtp_next_rid + 8, mtp_next_rid + 9
    mtp_cap_id = mtp_id_base + 2
    mtp_role_id = mtp_id_base + 3
    mtp_sur_id = mtp_id_base + 4

    cap_children = ([r_mtp_role_el] if add_mtp_role else []) + [r_mtp_sur_el]
    cap_el, cap_dt = make_ve_pair(
        r_mtp_cap_el,
        r_mtp_cap_dt,
        1007,
        mtp_cap_id,
        "fea-tile-face-capsule",
        ["fea-tile-face-capsule"],
        cap_children,
        ignore_picking=True,
    )
    mtp_new: list[dict] = [cap_el, cap_dt]

    # Surname SIText cloned from FormationPositionFilled [1020]/[1032]
    # (kind 1 direct binding, DebugDisplay "[Surname]"). The root
    # BindingRemapperComponent [1004] maps `person` -> `player.Person` where
    # `player` -> `Position.MatchPlayer`, so `person.ShirtName` resolves to
    # Position.MatchPlayer.Person.ShirtName.
    sur_el = copy.deepcopy(fpf_by_rid[1020])
    sur_el["rid"] = r_mtp_sur_el
    sur_el["data"]["m_Id"] = mtp_sur_id
    sur_el["data"]["m_Parent"] = {"rid": r_mtp_cap_el}
    sur_el["data"]["m_Children"] = []
    sur_el["data"]["m_RuleIndex"] = -1
    sur_el["data"]["m_Classes"] = ["fea-tile-surname"]
    sur_el["data"]["m_SerializedData"] = {"rid": r_mtp_sur_dt}
    sur_dt = copy.deepcopy(fpf_by_rid[1032])
    sur_dt["rid"] = r_mtp_sur_dt
    sur_dt["data"]["uxmlAssetId"] = mtp_sur_id
    sur_dt["data"]["pickingMode"] = 1
    sur_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
    sur_dt["data"]["DebugDisplay"] = "[Surname]"
    sur_dt["data"]["DebugDisplay_UxmlAttributeFlags"] = 1
    sur_dt["data"]["TextBinding"]["m_kind"] = 1
    sur_dt["data"]["TextBinding"]["m_direct"]["Path"]["m_path"] = "person.ShirtName"
    sur_dt["data"]["TextBinding"]["m_direct"]["Nullable"] = 0
    sur_dt["data"]["TextBinding_UxmlAttributeFlags"] = 1
    mtp_new.extend([sur_el, sur_dt])

    if add_mtp_role:
        # Role abbreviation SIText cloned from FormationPositionFilled
        # [1040]/[1044]: visualFunction GUID f97abdf5... with the exact
        # 206-byte `[%tactical_role#1-short]` + `roledata` argument stream.
        role_el = copy.deepcopy(fpf_by_rid[1040])
        role_el["rid"] = r_mtp_role_el
        role_el["data"]["m_Id"] = mtp_role_id
        role_el["data"]["m_Parent"] = {"rid": r_mtp_cap_el}
        role_el["data"]["m_Children"] = []
        role_el["data"]["m_RuleIndex"] = -1
        role_el["data"]["m_Classes"] = ["fea-tile-role"]
        role_el["data"]["m_SerializedData"] = {"rid": r_mtp_role_dt}
        role_dt = copy.deepcopy(fpf_by_rid[1044])
        role_dt["rid"] = r_mtp_role_dt
        role_dt["data"]["uxmlAssetId"] = mtp_role_id
        role_dt["data"]["pickingMode"] = 1
        role_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
        role_dt["data"]["DebugDisplay_UxmlAttributeFlags"] = 1
        role_dt["data"]["TextBinding_UxmlAttributeFlags"] = 1
        mtp_new.extend([role_el, role_dt])

        # `roledata` DynamicReferenceScopeValue cloned verbatim from
        # FormationPositionFilled BindingRoot data [1003].
        fpf_roledata = next(
            (
                copy.deepcopy(v)
                for v in (fpf_by_rid[1003]["data"].get("ValueProperties") or [])
                if v.get("m_name") == "roledata"
            ),
            None,
        )
        assert fpf_roledata is not None, "roledata ValueProperty not found in FormationPositionFilled"
        mtp_values = mtp_root_data["data"].setdefault("ValueProperties", [])
        if not any(v.get("m_name") == "roledata" for v in mtp_values):
            mtp_values.append(fpf_roledata)
            mtp_root_data["data"]["ValueProperties_UxmlAttributeFlags"] = 1

    # Insert the capsule under [1007] right after [1012] (the fixed 24x24 kit
    # box), so the capsule is laid out below the kit box instead of being
    # clipped inside it. [1012].m_Children stays [1014]; no vanilla node is
    # removed.
    mtp_by_rid[1007]["data"]["m_Children"] = [
        {"rid": 1012},
        {"rid": r_mtp_cap_el},
    ]

    mtp_refs.extend([mtp_rem_el, mtp_rem_dt, mtp_pic_el, mtp_pic_dt])
    mtp_refs.extend(mtp_new)
    mtp_refs.sort(key=lambda r: r["rid"])
    mtp_shirt_el["data"]["m_Children"] = [{"rid": r_mtp_rem_el}]
    validate_vta_refids(t_mtp, "MatchTacticsPositionFilledMedium(pre-save)")
    objs[PID_MATCH_TACTICS_POS_MED].save_typetree(t_mtp)

    # --- Touchline squad strip: real face instead of the 2D shirt ---
    # The strip's own BindingRemapper already exposes `person` ->
    # `playerinfo.person`, so the cloned PersonPicture binds without a new
    # data path. Only the template instance and its serialized data are
    # cloned from the donor document.
    def patch_gw_face(tt: dict, donor: dict, id_base: int, slot_class: str) -> None:
        refs = tt["references"]["RefIds"]
        by_rid = {r["rid"]: r for r in refs}
        shirt_el = next(
            (
                r
                for r in refs
                if (r.get("type") or {}).get("class") == "VisualElementAsset"
                and (
                    ((by_rid.get((((r.get("data") or {}).get("m_SerializedData") or {}).get("rid"))) or {}).get("data") or {})
                    .get("name")
                    == "Shirt"
                )
            ),
            None,
        )
        assert shirt_el is not None, "Shirt element not found in the squad strip cell"

        kit_child_rid = None
        for c in shirt_el["data"]["m_Children"]:
            c_rec = by_rid.get(c["rid"]) or {}
            if (c_rec.get("type") or {}).get("class") != "VisualElementAsset":
                continue
            sd = ((c_rec.get("data") or {}).get("m_SerializedData") or {}).get("rid")
            sd_type = ((by_rid.get(sd) or {}).get("type") or {}).get("class", "")
            sd_name = ((by_rid.get(sd) or {}).get("data") or {}).get("name", "")
            if "FMTacticsShirt" in sd_type or sd_name == "ShirtImage":
                kit_child_rid = c["rid"]
                break
        assert kit_child_rid is not None, "2D shirt child not found in the squad strip cell"

        shirt_el["data"]["m_RuleIndex"] = -1
        for cls_name in (slot_class, "fea-strip-face-slot"):
            if cls_name not in shirt_el["data"]["m_Classes"]:
                shirt_el["data"]["m_Classes"].append(cls_name)

        kit_rec = by_rid.get(kit_child_rid)
        if kit_rec is not None and "fea-strip-kit" not in kit_rec["data"]["m_Classes"]:
            kit_rec["data"]["m_Classes"].append("fea-strip-kit")

        donor_by = {r["rid"]: r for r in donor["references"]["RefIds"]}
        tpl = next(
            r
            for r in donor_by.values()
            if (r.get("data") or {}).get("m_TemplateAlias") == "PersonPicture"
        )

        def closure_rids(value) -> list[int]:
            out: list[int] = []
            if isinstance(value, dict):
                for key, item in value.items():
                    if key == "m_Parent":
                        continue
                    if key == "rid" and isinstance(item, int):
                        out.append(item)
                    else:
                        out.extend(closure_rids(item))
            elif isinstance(value, list):
                for item in value:
                    out.extend(closure_rids(item))
            return out

        order: list[int] = []
        seen: set[int] = set()
        stack = [tpl["rid"]]
        while stack:
            rid = stack.pop()
            if rid in seen or rid not in donor_by:
                continue
            seen.add(rid)
            order.append(rid)
            stack.extend(closure_rids(donor_by[rid].get("data") or {}))

        next_rid = max(r["rid"] for r in refs) + 40
        rid_map: dict[int, int] = {}
        for rid in order:
            rid_map[rid] = next_rid
            next_rid += 1

        def rewrite(value, is_root: bool):
            if isinstance(value, dict):
                out = {}
                for key, item in value.items():
                    if key == "rid" and isinstance(item, int):
                        if item in rid_map:
                            out[key] = rid_map[item]
                        elif is_root:
                            out[key] = shirt_el["rid"]
                        else:
                            out[key] = rid_map[tpl["rid"]]
                    else:
                        out[key] = rewrite(item, is_root)
                return out
            if isinstance(value, list):
                return [rewrite(item, is_root) for item in value]
            return value

        cloned: list[dict] = []
        for rid in order:
            record = copy.deepcopy(donor_by[rid])
            record["rid"] = rid_map[rid]
            record["data"] = rewrite(record.get("data") or {}, is_root=(rid == tpl["rid"]))
            if "m_RuleIndex" in record["data"]:
                record["data"]["m_RuleIndex"] = -1
            cloned.append(record)
        refs.extend(cloned)

        known_usings = {u.get("alias") for u in tt.get("m_Usings") or []}
        for using in donor.get("m_Usings") or []:
            if using.get("alias") == "PersonPicture" and "PersonPicture" not in known_usings:
                tt.setdefault("m_Usings", []).append(copy.deepcopy(using))
                known_usings.add("PersonPicture")

        root_tpl = next(r for r in cloned if r["rid"] == rid_map[tpl["rid"]])
        root_tpl["data"].setdefault("m_Classes", []).extend(["fea-match-face", "fea-strip-face"])
        root_tpl["data"]["m_Parent"] = {"rid": shirt_el["rid"]}
        root_sd = (root_tpl["data"].get("m_SerializedData") or {}).get("rid")
        for record in cloned:
            if record["rid"] == root_sd:
                record["data"]["name"] = "fea-match-face"
                record["data"]["name_UxmlAttributeFlags"] = 1
            if isinstance(record["data"].get("m_Id"), int):
                record["data"]["m_Id"] = id_base
            if isinstance(record["data"].get("uxmlAssetId"), int):
                record["data"]["uxmlAssetId"] = id_base

        kids = shirt_el["data"]["m_Children"]
        idx = next(i for i, c in enumerate(kids) if c["rid"] == kit_child_rid)
        kids[idx] = {"rid": rid_map[tpl["rid"]]}

    patch_gw_face(
        trees[PID_SQUAD_OVERVIEW_PLAYER_BLOCK],
        donor_trees[PID_GW_PERSON_PICTURE_DONOR],
        710280000,
        "fea-subs-face-slot",
    )
    trees[PID_SQUAD_OVERVIEW_PLAYER_BLOCK]["references"]["RefIds"].sort(key=lambda r: r["rid"])
    validate_vta_refids(trees[PID_SQUAD_OVERVIEW_PLAYER_BLOCK], "SquadOverviewPlayerBlock(pre-save)")
    objs[PID_SQUAD_OVERVIEW_PLAYER_BLOCK].save_typetree(trees[PID_SQUAD_OVERVIEW_PLAYER_BLOCK])

    patch_gw_face(
        trees[PID_SQUAD_OVERVIEW_PLAYER_BLOCK_SMALL],
        donor_trees[PID_GW_PERSON_PICTURE_DONOR],
        710280500,
        "fea-subs-face-slot",
    )
    trees[PID_SQUAD_OVERVIEW_PLAYER_BLOCK_SMALL]["references"]["RefIds"].sort(key=lambda r: r["rid"])
    validate_vta_refids(trees[PID_SQUAD_OVERVIEW_PLAYER_BLOCK_SMALL], "SquadOverviewPlayerBlockSmall(pre-save)")
    objs[PID_SQUAD_OVERVIEW_PLAYER_BLOCK_SMALL].save_typetree(trees[PID_SQUAD_OVERVIEW_PLAYER_BLOCK_SMALL])

    # --- Team Talk / touchline shout name cells: face instead of kit icon ---
    # Both cells target the gameworld bundle, while the only plain
    # PersonPicture donor lives in the global bundle. The donor closure is the
    # ComponentElement 'PersonIcon' plus its BindingRemapperComponent and
    # PersonPicture template (8 records). Nothing is deleted: the face root is
    # inserted at index 0 of [1004] and the kit nodes are hidden through USS.
    if not VANILLA_GLOBAL_BUNDLE.is_file():
        raise SystemExit(f"Vanilla FM27 global VTA bundle not found: {VANILLA_GLOBAL_BUNDLE}")
    env_kit_donor = UnityPy.load(str(VANILLA_GLOBAL_BUNDLE))
    kit_donor_tree = None
    for obj in env_kit_donor.objects:
        if obj.type.name == "MonoBehaviour" and obj.path_id == PID_MATCH_FACE_DONOR:
            kit_donor_tree = obj.read_typetree()
            break
    assert kit_donor_tree is not None, "MatchDugoutEvent_PreMatchAdvice donor not found"
    assert kit_donor_tree.get("m_Name") == "MatchDugoutEvent_PreMatchAdvice"

    def patch_kit_cell_face(
        tt: dict,
        donor: dict,
        id_base: int,
        parent_rid: int,
        root_classes: list[str],
        person_path: str,
        hide_class_rid: int,
        hide_class: str,
    ) -> None:
        refs = tt["references"]["RefIds"]
        by_rid = {r["rid"]: r for r in refs}
        donor_by = {r["rid"]: r for r in donor["references"]["RefIds"]}

        def donor_data_name(record) -> str | None:
            sd = (record.get("data") or {}).get("m_SerializedData") or {}
            return ((donor_by.get(sd.get("rid")) or {}).get("data") or {}).get("name")

        person_icon = next(
            r
            for r in donor_by.values()
            if (r.get("type") or {}).get("class") == "VisualElementAsset"
            and donor_data_name(r) == "PersonIcon"
        )
        template = next(
            donor_by[c["rid"]]
            for c in person_icon["data"]["m_Children"]
            if (donor_by[c["rid"]].get("type") or {}).get("class") == "TemplateAsset"
            and (donor_by[c["rid"]].get("data") or {}).get("m_TemplateAlias") == "PersonPicture"
        )

        next_rid = max(r["rid"] for r in refs) + 40

        def closure_rids(value) -> list[int]:
            out: list[int] = []
            if isinstance(value, dict):
                for key, item in value.items():
                    if key == "m_Parent":
                        continue
                    if key == "rid" and isinstance(item, int):
                        out.append(item)
                    else:
                        out.extend(closure_rids(item))
            elif isinstance(value, list):
                for item in value:
                    out.extend(closure_rids(item))
            return out

        order: list[int] = []
        seen: set[int] = set()
        stack = [person_icon["rid"]]
        while stack:
            rid = stack.pop()
            if rid in seen or rid not in donor_by:
                continue
            seen.add(rid)
            order.append(rid)
            stack.extend(closure_rids(donor_by[rid].get("data") or {}))
        assert len(order) == 8, f"Unexpected PersonPicture closure: {order}"

        rid_map = {rid: next_rid + i for i, rid in enumerate(order)}
        root_rid = rid_map[person_icon["rid"]]

        def rewrite(value, is_root: bool):
            if isinstance(value, dict):
                out = {}
                for key, item in value.items():
                    if key == "rid" and isinstance(item, int):
                        if item in rid_map:
                            out[key] = rid_map[item]
                        elif is_root:
                            out[key] = parent_rid
                        else:
                            out[key] = root_rid
                    else:
                        out[key] = rewrite(item, is_root)
                return out
            if isinstance(value, list):
                return [rewrite(item, is_root) for item in value]
            return value

        cloned: list[dict] = []
        for rid in order:
            record = copy.deepcopy(donor_by[rid])
            record["rid"] = rid_map[rid]
            record["data"] = rewrite(record.get("data") or {}, is_root=(rid == person_icon["rid"]))
            if "m_RuleIndex" in record["data"]:
                record["data"]["m_RuleIndex"] = -1
            if "pickingMode" in record["data"]:
                record["data"]["pickingMode"] = 1
                if "pickingMode_UxmlAttributeFlags" in record["data"]:
                    record["data"]["pickingMode_UxmlAttributeFlags"] = 1
            cloned.append(record)
        refs.extend(cloned)

        known_usings = {u.get("alias") for u in tt.get("m_Usings") or []}
        for using in donor.get("m_Usings") or []:
            if using.get("alias") == "PersonPicture" and "PersonPicture" not in known_usings:
                tt.setdefault("m_Usings", []).append(copy.deepcopy(using))
                known_usings.add("PersonPicture")

        root = next(r for r in cloned if r["rid"] == root_rid)
        root["data"]["m_Classes"] = list(root_classes)
        root["data"]["m_Parent"] = {"rid": parent_rid}
        root_sd = (root["data"].get("m_SerializedData") or {}).get("rid")
        for record in cloned:
            if record["rid"] == root_sd:
                record["data"]["name"] = "fea-match-face"
                record["data"]["name_UxmlAttributeFlags"] = 1

        tpl = next(r for r in cloned if r["rid"] == rid_map[template["rid"]])
        if "fea-match-face" not in tpl["data"]["m_Classes"]:
            tpl["data"]["m_Classes"].append("fea-match-face")
        tpl["data"]["m_SerializedDataOverride"] = []
        tpl["data"]["m_AttributeOverrides"] = []
        tpl["data"]["m_SlotUsages"] = []
        for record in cloned:
            if (record.get("type") or {}).get("class") == "TemplateContainer/UxmlSerializedData":
                record["data"]["name"] = "fea-match-face"
                record["data"]["name_UxmlAttributeFlags"] = 1

        for record in cloned:
            data = record.get("data") or {}
            for mapping in data.get("Mappings") or []:
                if mapping.get("from") == "person":
                    mapping["to"]["m_path"] = person_path
                    mapping["type"]["id"] = 1145176065
            for prop in data.get("m_Properties") or []:
                if prop.get("name") == "mappings" and str(prop.get("value", "")).startswith("person:"):
                    prop["value"] = f"person:{person_path}:person"

        cloned_rids = set(rid_map.values())
        existing_ids: set[int] = set()
        for record in refs:
            if record["rid"] in cloned_rids:
                continue
            for key, value in (record.get("data") or {}).items():
                if key in ("m_Id", "uxmlAssetId", "m_ParentId") and isinstance(value, int):
                    existing_ids.add(value)
        id_map: dict[int, int] = {}
        next_elem_id = id_base
        for record in cloned:
            data = record.get("data") or {}
            for key in ("m_Id", "uxmlAssetId", "m_ParentId"):
                val = data.get(key)
                if isinstance(val, int) and val != 0:
                    if val not in id_map:
                        while next_elem_id in existing_ids:
                            next_elem_id += 1
                        id_map[val] = next_elem_id
                        existing_ids.add(next_elem_id)
                        next_elem_id += 1
                    data[key] = id_map[val]

        parent = by_rid[parent_rid]
        parent["data"]["m_Children"].insert(0, {"rid": root_rid})
        hide_rec = by_rid[hide_class_rid]
        if hide_class not in hide_rec["data"]["m_Classes"]:
            hide_rec["data"]["m_Classes"].append(hide_class)
        refs.sort(key=lambda r: r["rid"])

    patch_kit_cell_face(
        trees[PID_PLAYER_KIT_NAME_CELL],
        kit_donor_tree,
        710280000,
        parent_rid=1004,
        root_classes=["fea-match-face", "fea-kit-face-slot"],
        person_path="matchplayer.Person",
        hide_class_rid=1013,
        hide_class="fea-kit-hidden",
    )
    validate_vta_refids(trees[PID_PLAYER_KIT_NAME_CELL], "PlayerKitNameCell(pre-save)")
    objs[PID_PLAYER_KIT_NAME_CELL].save_typetree(trees[PID_PLAYER_KIT_NAME_CELL])

    patch_kit_cell_face(
        trees[PID_PLAYER_KIT_SHOUT_NAME_CELL],
        kit_donor_tree,
        710280500,
        parent_rid=1004,
        root_classes=["fea-match-face", "fea-kit-face-slot"],
        person_path="matchplayer.Person",
        hide_class_rid=1006,
        hide_class="fea-shout-kit-hidden",
    )
    validate_vta_refids(trees[PID_PLAYER_KIT_SHOUT_NAME_CELL], "PlayerKitShoutNameCell(pre-save)")
    objs[PID_PLAYER_KIT_SHOUT_NAME_CELL].save_typetree(trees[PID_PLAYER_KIT_SHOUT_NAME_CELL])

    # WTS Player Profile (Box 1-3 host: PlayerReportHeader; Box 4 isolated: PlayerAttributesLargeBlock)
    wts_gw = load_wts_vta_trees(VANILLA_BUNDLE, BUNDLE_NAME, (PID_PLAYER_REPORT_HEADER, PID_PLAYER_ATTRS_LARGE))
    trees[PID_PLAYER_REPORT_HEADER] = enhance_wts_player_report_header_vta(wts_gw[PID_PLAYER_REPORT_HEADER])
    validate_vta_refids(trees[PID_PLAYER_REPORT_HEADER], "PlayerReportHeader(pre-save)")
    objs[PID_PLAYER_REPORT_HEADER].save_typetree(trees[PID_PLAYER_REPORT_HEADER])

    trees[PID_PLAYER_ATTRS_LARGE] = strip_unwanted_player_attrs_blocks(wts_gw[PID_PLAYER_ATTRS_LARGE])
    validate_vta_refids(trees[PID_PLAYER_ATTRS_LARGE], "PlayerAttributesLargeBlock(pre-save)")
    objs[PID_PLAYER_ATTRS_LARGE].save_typetree(trees[PID_PLAYER_ATTRS_LARGE])


    # =========================================================================
    # 4. Save gameworld bundle in memory, reload via UnityPy & build deltas
    # =========================================================================
    patched_bundle_bytes = env.file.save(packer="lz4")
    verify_env = UnityPy.load(patched_bundle_bytes)
    target_meta = [
        (PID_SECNAV, "SecondaryNavigationBar"),
        (PID_PITCH_SINGLE, "TacticalPlannerCollapsablePitchesSingle"),
        (PID_PITCH_HEADER, "TacticalPlannerTeamShapePitchHeader"),
        (PID_PORTAL_ADAPTIVE, "PortalAdaptiveContentBlock"),
        (PID_TACTICS_POS_COMBINED, "TacticsPositionCombined"),
        (PID_TACTICS_POS_DETAILED, "TacticsPositionDetailed"),
        (PID_CLUB_HONOURS_BLOCK, "ClubHistoryHonoursBlock"),
        (PID_CLUB_HONOUR_ROW, "ClubHistoryHonourCardRow"),
        (PID_CLUB_SITE_BLOCK, "ClubSiteBlock"),
        (PID_CLUB_FAC_STADIUM, "ClubFacilitiesStadiumBlock"),
        (PID_FORMATION_POS_FILLED, "FormationPositionFilled"),
        (PID_MATCH_TACTICS_POS_MED, "MatchTacticsPositionFilledMedium"),
        (PID_SQUAD_OVERVIEW_PLAYER_BLOCK, "SquadOverviewPlayerBlock"),
        (PID_SQUAD_OVERVIEW_PLAYER_BLOCK_SMALL, "SquadOverviewPlayerBlockSmall"),
        (PID_PLAYER_KIT_NAME_CELL, "PlayerKitNameCell"),
        (PID_PLAYER_KIT_SHOUT_NAME_CELL, "PlayerKitShoutNameCell"),
        (PID_PLAYER_REPORT_HEADER, "PlayerReportHeader"),
        (PID_PLAYER_ATTRS_LARGE, "PlayerAttributesLargeBlock"),
    ]
    gameworld_patches = []
    total_inserted = 0

    for pid, expected_name in target_meta:
        found = None
        for obj in verify_env.objects:
            if obj.type.name == "MonoBehaviour" and obj.path_id == pid:
                found = obj
                break
        assert found is not None, f"Reload missing {expected_name}"
        vt = found.read_typetree()
        assert vt["m_Name"] == expected_name
        if pid in (
            PID_MATCH_TACTICS_POS_MED,
            PID_SQUAD_OVERVIEW_PLAYER_BLOCK,
            PID_SQUAD_OVERVIEW_PLAYER_BLOCK_SMALL,
            PID_PLAYER_KIT_NAME_CELL,
            PID_PLAYER_KIT_SHOUT_NAME_CELL,
            PID_PLAYER_REPORT_HEADER,
            PID_PLAYER_ATTRS_LARGE,
        ):
            ref_stats = validate_vta_refids(vt, expected_name)
            print(
                f"[RefIds OK] {expected_name}: refs={ref_stats['refs']} "
                f"ve={ref_stats['visual_element_assets']} template={ref_stats['template_assets']} "
                f"referenced={ref_stats['referenced']}"
            )
        patched_raw = bytes(found.get_raw_data())
        orig_raw = orig_raws[pid]
        assert patched_raw != orig_raw, f"{expected_name} did not change"
        ops = make_delta(orig_raw, patched_raw)
        assert apply_delta(orig_raw, ops) == patched_raw, f"Delta verification failed for {expected_name}"
        ins = sum(len(base64.b64decode(o["data"])) for o in ops if o["op"] == "insert")
        total_inserted += ins
        orig_sha = hashlib.sha256(orig_raw).hexdigest()
        patched_sha = hashlib.sha256(patched_raw).hexdigest()
        print(f"[OK] {expected_name}: {len(orig_raw)} -> {len(patched_raw)} bytes (+{ins} inserted bytes, {len(ops)} ops)")
        gameworld_patches.append({
            "assetName": expected_name,
            "pathId": pid,
            "originalSha256": orig_sha,
            "patchedSha256": patched_sha,
            "originalSize": len(orig_raw),
            "patchedSize": len(patched_raw),
            "ops": ops,
        })

    # =========================================================================
    # 5. Bundle 2: ui-tileslayouts_assets_all.bundle — Portal-Medium & Portal-Small
    #    Keeps Messages on the left (as requested!) + Right Column intact,
    #    replaces FixtureSchedule on Medium/Small with TransferBudget & WageBudget.
    #    Portal-Large (Messages 0..6, PortalAdaptiveContent 6..16, Right Col 16..20)
    #    stays clean with Messages on the left!
    # =========================================================================
    if not VANILLA_TILES_BUNDLE.is_file():
        raise SystemExit(f"Vanilla FM27 tiles bundle not found: {VANILLA_TILES_BUNDLE}")

    env_tiles = UnityPy.load(str(VANILLA_TILES_BUNDLE))
    tile_pids = (
        PID_PORTAL_LARGE,
        PID_PORTAL_MEDIUM,
        PID_PORTAL_SMALL,
        PID_CAL_FIX_LARGE,
        PID_CAL_FIX_STANDARD,
        PID_CAL_FIX_SMALL,
        PID_MM_HAS_SAVE_LARGE,
        PID_MM_HAS_SAVE_STORE_LARGE_FMC,
        PID_MM_NEW_GAME_LARGE,
        PID_MM_NEW_GAME_STORE_LARGE_FMC,
    )
    t_objs = {}
    t_orig_raws = {}
    t_trees = {}
    for obj in env_tiles.objects:
        if obj.type.name == "MonoBehaviour" and obj.path_id in tile_pids:
            t_objs[obj.path_id] = obj
            t_orig_raws[obj.path_id] = bytes(obj.get_raw_data())
            t_trees[obj.path_id] = obj.read_typetree()
    assert len(t_objs) == len(tile_pids), f"Missing tile compositions: found {list(t_objs.keys())}"

    pl_comps = t_trees[PID_PORTAL_LARGE]["m_gridComponents"]
    tpl_transfer = copy.deepcopy(next(c for c in pl_comps if c["m_elementID"] == "TransferBudget"))
    tpl_wage = copy.deepcopy(next(c for c in pl_comps if c["m_elementID"] == "WageBudget"))

    # Portal-Medium (16x8): keep Messages (0,0,4x8) & PortalAdaptiveContent (4,0,8x8),
    # replace FixtureSchedule (12,4,4x4) with TransferBudget (12,4,4x2) + WageBudget (12,6,4x2)
    new_pm = [c for c in t_trees[PID_PORTAL_MEDIUM]["m_gridComponents"] if c["m_elementID"] != "FixtureSchedule"]
    tb_med = copy.deepcopy(tpl_transfer)
    tb_med["m_location"] = {"x": 12, "y": 4, "width": 4, "height": 2}
    tb_med["m_features"] = 0
    wb_med = copy.deepcopy(tpl_wage)
    wb_med["m_location"] = {"x": 12, "y": 6, "width": 4, "height": 2}
    wb_med["m_features"] = 0
    new_pm.extend([tb_med, wb_med])
    t_trees[PID_PORTAL_MEDIUM]["m_gridComponents"] = new_pm
    t_objs[PID_PORTAL_MEDIUM].save_typetree(t_trees[PID_PORTAL_MEDIUM])

    # Portal-Small (12x8): keep Messages (0,0,4x8) & PortalAdaptiveContent (4,0,4x8),
    # replace FixtureSchedule (8,4,4x4) with TransferBudget (8,4,4x2) + WageBudget (8,6,4x2)
    new_ps = [c for c in t_trees[PID_PORTAL_SMALL]["m_gridComponents"] if c["m_elementID"] != "FixtureSchedule"]
    tb_sm = copy.deepcopy(tpl_transfer)
    tb_sm["m_location"] = {"x": 8, "y": 4, "width": 4, "height": 2}
    tb_sm["m_features"] = 0
    wb_sm = copy.deepcopy(tpl_wage)
    wb_sm["m_location"] = {"x": 8, "y": 6, "width": 4, "height": 2}
    wb_sm["m_features"] = 0
    new_ps.extend([tb_sm, wb_sm])
    t_trees[PID_PORTAL_SMALL]["m_gridComponents"] = new_ps
    t_objs[PID_PORTAL_SMALL].save_typetree(t_trees[PID_PORTAL_SMALL])

    # Calendar -> Fixtures Left/Right Swap (Large 20x9, Standard 16x7, Small 12x7):
    # Move Selected Match / Compact Square FEA TV column to LEFT, Fixtures table to RIGHT.
    cal_swaps = {
        PID_CAL_FIX_LARGE: {
            "FixtureTeamBody": {"x": 0, "y": 0, "width": 6, "height": 7},
            "PreviousMeetings": {"x": 0, "y": 7, "width": 4, "height": 2},
            "MatchReport": {"x": 4, "y": 7, "width": 2, "height": 2},
            "CalendarFixtures": {"x": 6, "y": 0, "width": 14, "height": 9},
        },
        PID_CAL_FIX_STANDARD: {
            "FixtureTeamBody": {"x": 0, "y": 0, "width": 4, "height": 5},
            "PreviousMeetings": {"x": 0, "y": 5, "width": 2, "height": 2},
            "MatchReport": {"x": 2, "y": 5, "width": 2, "height": 2},
            "CalendarFixtures": {"x": 4, "y": 0, "width": 12, "height": 7},
        },
        PID_CAL_FIX_SMALL: {
            "FixtureTeamBody": {"x": 0, "y": 0, "width": 4, "height": 5},
            "PreviousMeetings": {"x": 0, "y": 5, "width": 2, "height": 2},
            "MatchReport": {"x": 2, "y": 5, "width": 2, "height": 2},
            "CalendarFixtures": {"x": 4, "y": 0, "width": 8, "height": 7},
        },
    }
    for pid, locs in cal_swaps.items():
        for comp in t_trees[pid]["m_gridComponents"]:
            eid = comp["m_elementID"]
            if eid in locs:
                comp["m_location"] = locs[eid]
        t_objs[pid].save_typetree(t_trees[pid])

    # =========================================================================
    # Main menu composition (Large breakpoint): reorder m_gridComponents to a
    # clean 2-column flow (top-to-bottom, left-to-right) so cards don't overlap
    # and MarketingBanner/Store at the bottom isn't clipped.
    # =========================================================================
    mm_reorder = {
        PID_MM_HAS_SAVE_LARGE: [
            "LoadMostRecentSave",
            "MainMenuStartNewCareer",
            "MainMenuLoadGame",
            "MainMenuOnline",
            "MarketingBanner",
        ],
        PID_MM_HAS_SAVE_STORE_LARGE_FMC: [
            "LoadMostRecentSave",
            "MainMenuStartNewCareer",
            "MainMenuLoadGame",
            "MainMenuOnline",
            "MainMenuStore",
        ],
        PID_MM_NEW_GAME_LARGE: [
            "MainMenuStartNewCareer",
            "MainMenuLoadGame",
            "MainMenuOnline",
            "MarketingBanner",
        ],
        PID_MM_NEW_GAME_STORE_LARGE_FMC: [
            "MainMenuStartNewCareer",
            "MainMenuLoadGame",
            "MainMenuOnline",
            "MainMenuStore",
        ],
    }
    mm_changed_pids = set()
    for pid, order in mm_reorder.items():
        comps = t_trees[pid]["m_gridComponents"]
        by_id = {c["m_elementID"]: c for c in comps}
        assert set(by_id.keys()) == set(order), f"{pid}: component set mismatch {set(by_id.keys())} vs {set(order)}"
        orig_order = [c["m_elementID"] for c in comps]
        if orig_order == order:
            print(f"[SKIP] {pid}: already in desired order ({order})")
            continue
        t_trees[pid]["m_gridComponents"] = [by_id[eid] for eid in order]
        t_objs[pid].save_typetree(t_trees[pid])
        mm_changed_pids.add(pid)

    patched_tiles_bytes = env_tiles.file.save(packer="lz4")
    verify_tiles = UnityPy.load(patched_tiles_bytes)
    tiles_meta = [
        (PID_PORTAL_MEDIUM, "Portal-Medium"),
        (PID_PORTAL_SMALL, "Portal-Small"),
        (PID_CAL_FIX_LARGE, "CalendarToolFixturesGridComposition-Large"),
        (PID_CAL_FIX_STANDARD, "CalendarToolFixturesGridComposition-Standard"),
        (PID_CAL_FIX_SMALL, "CalendarToolFixturesGridComposition-Small"),
        (PID_MM_HAS_SAVE_LARGE, "MainMenuHasSaveComposition-Large"),
        (PID_MM_HAS_SAVE_STORE_LARGE_FMC, "MainMenuHasSaveCompositionWithStore-Large-FMC"),
        (PID_MM_NEW_GAME_LARGE, "MainMenuNewGameComposition-Large"),
        (PID_MM_NEW_GAME_STORE_LARGE_FMC, "MainMenuNewGameCompositionWithStore-Large-FMC"),
    ]
    tiles_patches = []
    for pid, expected_name in tiles_meta:
        found = next((o for o in verify_tiles.objects if o.type.name == "MonoBehaviour" and o.path_id == pid), None)
        assert found is not None, f"Reload missing {expected_name}"
        vt = found.read_typetree()
        assert vt["m_Name"] == expected_name
        patched_raw = bytes(found.get_raw_data())
        orig_raw = t_orig_raws[pid]
        if patched_raw == orig_raw:
            print(f"[SKIP] {expected_name}: no change (already in desired order)")
            continue
        ops = make_delta(orig_raw, patched_raw)
        assert apply_delta(orig_raw, ops) == patched_raw, f"Delta verification failed for {expected_name}"
        ins = sum(len(base64.b64decode(o["data"])) for o in ops if o["op"] == "insert")
        total_inserted += ins
        orig_sha = hashlib.sha256(orig_raw).hexdigest()
        patched_sha = hashlib.sha256(patched_raw).hexdigest()
        print(f"[OK] {expected_name}: {len(orig_raw)} -> {len(patched_raw)} bytes (+{ins} inserted bytes, {len(ops)} ops)")
        tiles_patches.append({
            "assetName": expected_name,
            "pathId": pid,
            "originalSha256": orig_sha,
            "patchedSha256": patched_sha,
            "originalSize": len(orig_raw),
            "patchedSize": len(patched_raw),
            "ops": ops,
        })

    # =========================================================================
    # 6. Bundle 3: ui-visualtreeassets_assets_globalvisualtreeassetpreload.bundle
    #    CalendarFixtureCard_MaxRes & CalendarFixtureCard_MinRes:
    #    Wrap [1007] Header inside Compact Square Retro CRT FEA TV with:
    #      - Live match-venue stadium photo (fea_home -> fixture.HomeTeam)
    #      - 22 real official club TV logos at top-left (empty for other clubs)
    #      - Compact square bezel overlay (assets/fea-tv-frame-compact.png)
    # =========================================================================
    if not VANILLA_GLOBAL_BUNDLE.is_file():
        raise SystemExit(f"Vanilla FM27 global VTA bundle not found: {VANILLA_GLOBAL_BUNDLE}")

    env_glob = UnityPy.load(str(VANILLA_GLOBAL_BUNDLE))
    g_objs = {}
    g_orig_raws = {}
    g_trees = {}
    for obj in env_glob.objects:
        if obj.type.name == "MonoBehaviour" and obj.path_id in (
            PID_CAL_CARD_MAX,
            PID_CAL_CARD_MIN,
            PID_CLUB_SITE_HEADER,
            PID_GLOBAL_TEMPLATES,
            PID_MATCH_POS_FILLED,
            PID_PAST_MATCH_POS_FILLED,
            PID_TEAM_FORM_SUBS_ROW,
            PID_MATCH_FACE_DONOR,
            PID_REPORT_PLAYER_BANNER_MAX,
            PID_ATTRIBUTES_TABLE_TEMPLATE,
            PID_LOADING_SCREEN,
        ):
            g_objs[obj.path_id] = obj
            g_orig_raws[obj.path_id] = bytes(obj.get_raw_data())
            g_trees[obj.path_id] = obj.read_typetree()

    assert (
        PID_CAL_CARD_MAX in g_objs
        and PID_CAL_CARD_MIN in g_objs
        and PID_CLUB_SITE_HEADER in g_objs
        and PID_GLOBAL_TEMPLATES in g_objs
        and PID_MATCH_POS_FILLED in g_objs
        and PID_PAST_MATCH_POS_FILLED in g_objs
        and PID_TEAM_FORM_SUBS_ROW in g_objs
        and PID_MATCH_FACE_DONOR in g_objs
        and PID_REPORT_PLAYER_BANNER_MAX in g_objs
        and PID_ATTRIBUTES_TABLE_TEMPLATE in g_objs
        and PID_LOADING_SCREEN in g_objs
    )

    g_tpl_refs = g_trees[PID_GLOBAL_TEMPLATES]["references"]["RefIds"]
    g_tpl_remapper = copy.deepcopy(
        next(r for r in g_tpl_refs if r["type"]["class"] == "BindingRemapper/UxmlSerializedData")
    )
    g_tpl_stylesetter = copy.deepcopy(
        next(r for r in g_tpl_refs if r["type"]["class"] == "SIStyleSetter/UxmlSerializedData")
    )
    g_tpl_siimage = copy.deepcopy(
        next(r for r in g_tpl_refs if r["type"]["class"] == "SIImage/UxmlSerializedData")
    )
    g_tpl_ve = copy.deepcopy(
        next(
            r
            for r in g_trees[PID_LOADING_SCREEN]["references"]["RefIds"]
            if (r.get("type") or {}).get("class") == "VisualElement/UxmlSerializedData"
        )
    )

    def patch_brand_overlay(
        tt: dict,
        label: str,
        parent_rid: int,
        name: str,
        classes: list[str],
        elem_id: int,
        insert_at: int | None = None,
        before_rid: int | None = None,
    ) -> None:
        refs = tt["references"]["RefIds"]
        by_rid = {r["rid"]: r for r in refs}
        parent_el = by_rid[parent_rid]
        used_ids = {
            (rec.get("data") or {}).get(key)
            for rec in refs
            for key in ("m_Id", "uxmlAssetId")
            if isinstance((rec.get("data") or {}).get(key), int)
        }
        assert elem_id not in used_ids, f"{label}: element id {elem_id} already in use"
        r_el = max(r["rid"] for r in refs) + 20
        r_dt = r_el + 1
        el = make_ve_asset(
            r_el, parent_rid, elem_id, "UnityEngine.UIElements.VisualElement", classes, r_dt, []
        )
        dt = copy.deepcopy(g_tpl_ve)
        dt["rid"] = r_dt
        dt["data"]["uxmlAssetId"] = elem_id
        dt["data"]["name"] = name
        dt["data"]["name_UxmlAttributeFlags"] = 1
        dt["data"]["pickingMode"] = 1
        dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
        children = parent_el["data"]["m_Children"]
        if insert_at is None:
            children.append({"rid": r_el})
        else:
            # Stay below a vanilla layer (e.g. the game-center prompt) that must keep drawing on top.
            assert 0 <= insert_at <= len(children), f"{label}: insert_at {insert_at} out of range"
            assert before_rid is None or children[insert_at].get("rid") == before_rid, (
                f"{label}: expected rid {before_rid} at index {insert_at}"
            )
            children.insert(insert_at, {"rid": r_el})
        refs.extend([el, dt])
        refs.sort(key=lambda r: r["rid"])
        validate_vta_refids(tt, f"{label}(pre-save)")

    def patch_calendar_card_tv(tt: dict, id_base: int) -> None:
        refs = tt["references"]["RefIds"]
        by_rid = {r["rid"]: r for r in refs}
        header_el = by_rid[1007]
        tpl_ve = copy.deepcopy(by_rid[header_el["data"]["m_SerializedData"]["rid"]])

        # Add compact TV stage class to [1007] Header
        if "fea-cal-tv-stage" not in header_el["data"]["m_Classes"]:
            header_el["data"]["m_Classes"].append("fea-cal-tv-stage")

        orig_header_kids = [c["rid"] for c in header_el["data"]["m_Children"]]
        assert len(orig_header_kids) == 2, f"Expected [Background, Content], got {orig_header_kids}"

        next_rid = max(r["rid"] for r in refs) + 20
        added: list[dict] = []

        def alloc2() -> tuple[int, int]:
            nonlocal next_rid
            a, b = next_rid, next_rid + 1
            next_rid += 2
            return a, b

        def make_ve_pair_g(
            el_rid: int,
            dt_rid: int,
            parent_rid: int,
            elem_id: int,
            name: str,
            classes: list[str],
            children: list[int],
            ignore_picking: bool = False,
        ) -> list[dict]:
            el = make_ve_asset(
                el_rid, parent_rid, elem_id, "UnityEngine.UIElements.VisualElement", classes, dt_rid, children
            )
            dt = copy.deepcopy(tpl_ve)
            dt["rid"] = dt_rid
            d = dt["data"]
            d["uxmlAssetId"] = elem_id
            d["name"] = name
            d["name_UxmlAttributeFlags"] = 1
            d["pickingMode"] = 1 if ignore_picking else 0
            d["pickingMode_UxmlAttributeFlags"] = 1 if ignore_picking else 0
            return [el, dt]

        r_shell_el, r_shell_dt = alloc2()
        r_clip_el, r_clip_dt = alloc2()
        r_stad_remap_el, r_stad_remap_dt = alloc2()
        r_stad_img_el, r_stad_img_dt = alloc2()
        r_bug_anc_el, r_bug_anc_dt = alloc2()
        r_club_remap_el, r_club_remap_dt = alloc2()
        r_bug_logo_el, r_bug_logo_dt = alloc2()
        r_bezel_el, r_bezel_dt = alloc2()

        # 22 chained SIStyleSetters for official club TV logos
        first_setter_rid = next_rid
        setter_parent = r_club_remap_el
        setter_chain: list[dict] = []
        for idx_ch, (slug, club_uid) in enumerate(TV_CHANNEL_CLUBS):
            s_el_rid, s_dt_rid = alloc2()
            next_child_rid = next_rid if idx_ch < len(TV_CHANNEL_CLUBS) - 1 else r_bug_logo_el
            eid = id_base + 100 + idx_ch
            s_el = make_ve_asset(
                s_el_rid,
                setter_parent,
                eid,
                "SI.Bindable.SIStyleSetter",
                ["fea-tv-bug-setter"],
                s_dt_rid,
                [next_child_rid],
            )
            s_dt = copy.deepcopy(g_tpl_stylesetter)
            s_dt["rid"] = s_dt_rid
            sd = s_dt["data"]
            sd["uxmlAssetId"] = eid
            sd["name"] = f"fea-cal-tv-setter-{slug}"
            sd["name_UxmlAttributeFlags"] = 1
            sd["pickingMode"] = 1
            sd["pickingMode_UxmlAttributeFlags"] = 1
            sd["BindFunction"] = {
                "m_target": {"m_guid": "140747f179a528b4b9e2447e9eb7122f"},
                "m_inputs": {
                    "m_variable": {
                        "m_argumentBytes": build_int_eq_style_args(
                            "fea_club.UniqueId", club_uid, f"fea-tv-ch-{slug}", ""
                        )
                    }
                },
                "m_outputs": {"m_variable": {"m_argumentBytes": []}},
            }
            sd["BindFunction_UxmlAttributeFlags"] = 1
            setter_chain.extend([s_el, s_dt])
            setter_parent = s_el_rid

        # Reparent original [Background, Content] under r_clip_el
        for krid in orig_header_kids:
            by_rid[krid]["data"]["m_Parent"] = {"rid": r_clip_el}

        # Build compact square FEA TV shell
        added.extend(
            make_ve_pair_g(
                r_shell_el, r_shell_dt, 1007, id_base + 1, "fea-cal-tv-shell", ["fea-cal-tv-shell"], [r_clip_el, r_bezel_el]
            )
        )
        added.extend(
            make_ve_pair_g(
                r_clip_el,
                r_clip_dt,
                r_shell_el,
                id_base + 2,
                "fea-cal-tv-screen-clip",
                ["fea-cal-tv-screen-clip"],
                [r_stad_remap_el, orig_header_kids[0], orig_header_kids[1], r_bug_anc_el],
            )
        )

        # Live match-venue stadium background (fea_home -> fixture.HomeTeam)
        sr_el = make_ve_asset(
            r_stad_remap_el,
            r_clip_el,
            id_base + 3,
            "SI.Bindable.BindingRemapper",
            ["fea-tv-stadium-wrap"],
            r_stad_remap_dt,
            [r_stad_img_el],
        )
        sr_dt = copy.deepcopy(g_tpl_remapper)
        sr_dt["rid"] = r_stad_remap_dt
        sr_dt["data"]["uxmlAssetId"] = id_base + 3
        sr_dt["data"]["name"] = "fea-cal-tv-stadium-remapper"
        sr_dt["data"]["name_UxmlAttributeFlags"] = 1
        sr_dt["data"]["pickingMode"] = 1
        sr_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
        sr_dt["data"]["Mappings"] = [{
            "m_serialisedType": 0,
            "from": "fea_home",
            "to": {"m_path": "fixture.HomeTeam"},
            "type": {"id": 1145176088},
        }]
        sr_dt["data"]["Mappings_UxmlAttributeFlags"] = 1

        si_el = make_ve_asset(
            r_stad_img_el,
            r_stad_remap_el,
            id_base + 4,
            "SI.Bindable.SIImage",
            ["fea-tv-stadium-bg"],
            r_stad_img_dt,
            [],
        )
        si_dt = copy.deepcopy(g_tpl_siimage)
        si_dt["rid"] = r_stad_img_dt
        sid = si_dt["data"]
        sid["uxmlAssetId"] = id_base + 4
        sid["name"] = "fea-cal-tv-stadium-bg"
        sid["name_UxmlAttributeFlags"] = 1
        sid["pickingMode"] = 1
        sid["pickingMode_UxmlAttributeFlags"] = 1
        if "source" in sid:
            sid["source"] = {"m_FileID": 0, "m_PathID": 0}
            sid["source_UxmlAttributeFlags"] = 0
        if "scaleMode" in sid:
            sid["scaleMode"] = 1  # Unity ScaleMode.ScaleAndCrop (centered, fills TV glass cleanly)
            sid["scaleMode_UxmlAttributeFlags"] = 1
        if "ScaleMode" in sid:
            sid["ScaleMode"] = 1  # SIImage ScaleMode.ScaleAndCrop
            sid["ScaleMode_UxmlAttributeFlags"] = 1
        if "uv_UxmlAttributeFlags" in sid:
            sid["uv_UxmlAttributeFlags"] = 0
        sid["Binding"] = {
            "m_kind": 2,
            "m_direct": {"Path": {"m_path": ""}, "Nullable": 0},
            "m_visualFunction": {
                # Team kit image via DynamicReference (NOT UniqueId/DynamicNumber):
                # ResourceType 6 (Kit2D) -> graphics/pictures/team/<id>/kits/fea-stadium
                "m_target": {"m_guid": "6579775e848422d42a8a5ab277ded932"},
                "m_inputs": {
                    "m_variable": {
                        "m_argumentBytes": build_dyn_kit_image_args("fea_home.KitHome", 6, "fea-stadium", False)
                    }
                },
                "m_outputs": {"m_variable": {"m_argumentBytes": []}},
            },
        }
        sid["Binding_UxmlAttributeFlags"] = 1
        added.extend([sr_el, sr_dt, si_el, si_dt])

        # Top-left 22-club official TV logo overlay (fea_club -> human.club)
        added.extend(
            make_ve_pair_g(
                r_bug_anc_el,
                r_bug_anc_dt,
                r_clip_el,
                id_base + 5,
                "fea-cal-tv-bug-anchor",
                ["fea-cal-tv-bug-anchor"],
                [r_club_remap_el],
                ignore_picking=True,
            )
        )
        cr_el = make_ve_asset(
            r_club_remap_el,
            r_bug_anc_el,
            id_base + 6,
            "SI.Bindable.BindingRemapper",
            ["fea-tv-bug-setter"],
            r_club_remap_dt,
            [first_setter_rid],
        )
        cr_dt = copy.deepcopy(g_tpl_remapper)
        cr_dt["rid"] = r_club_remap_dt
        cr_dt["data"]["uxmlAssetId"] = id_base + 6
        cr_dt["data"]["name"] = "fea-cal-tv-club-remapper"
        cr_dt["data"]["name_UxmlAttributeFlags"] = 1
        cr_dt["data"]["pickingMode"] = 1
        cr_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
        cr_dt["data"]["Mappings"] = [{
            "m_serialisedType": 0,
            "from": "fea_club",
            "to": {"m_path": "human.club"},
            "type": {"id": 1145176067},
        }]
        cr_dt["data"]["Mappings_UxmlAttributeFlags"] = 1
        added.extend([cr_el, cr_dt])
        added.extend(setter_chain)
        added.extend(
            make_ve_pair_g(
                r_bug_logo_el,
                r_bug_logo_dt,
                setter_parent,
                id_base + 7,
                "fea-tv-bug-logo",
                ["fea-tv-bug-logo"],
                [],
                ignore_picking=True,
            )
        )

        # Compact square CRT Bezel Overlay (click-through)
        added.extend(
            make_ve_pair_g(
                r_bezel_el,
                r_bezel_dt,
                r_shell_el,
                id_base + 8,
                "fea-cal-tv-bezel",
                ["fea-cal-tv-bezel"],
                [],
                ignore_picking=True,
            )
        )

        header_el["data"]["m_Children"] = [{"rid": r_shell_el}]
        refs.extend(added)

    patch_calendar_card_tv(g_trees[PID_CAL_CARD_MAX], 710276000)
    g_objs[PID_CAL_CARD_MAX].save_typetree(g_trees[PID_CAL_CARD_MAX])

    patch_calendar_card_tv(g_trees[PID_CAL_CARD_MIN], 710277000)
    g_objs[PID_CAL_CARD_MIN].save_typetree(g_trees[PID_CAL_CARD_MIN])

    def patch_club_site_header(tt: dict, youth_env_donor: dict) -> None:
        if not any(u.get("alias") == "stats-star-ratings" for u in tt.get("m_Usings") or []):
            tt.setdefault("m_Usings", []).append({
                "alias": "stats-star-ratings",
                "path": "5eeba5af816c3414b9fea75685b55852",
                "asset": {"m_FileID": 0, "m_PathID": 0},
            })
        refs = tt["references"]["RefIds"]
        by_rid = {r["rid"]: r for r in refs}
        tpl_ve_h = copy.deepcopy(by_rid[by_rid[1013]["data"]["m_SerializedData"]["rid"]])
        tpl_div_el = copy.deepcopy(by_rid[1025])
        tpl_div_dt = copy.deepcopy(by_rid[by_rid[1025]["data"]["m_SerializedData"]["rid"]])

        for rid_t, cls_nm in (
            (1004, "fea-club-hdr-root"),
            (1011, "fea-hdr-hide"),
            (1007, "fea-club-hdr-rhs"),
            (1013, "fea-club-hdr-strip"),
            (1024, "fea-hdr-hide"),
            (1025, "fea-hdr-hide"),
        ):
            if cls_nm not in by_rid[rid_t]["data"]["m_Classes"]:
                by_rid[rid_t]["data"]["m_Classes"].append(cls_nm)

        h_rid = max(r["rid"] for r in refs) + 20
        h_added: list[dict] = []
        id_cur = 710281000

        def next_eid() -> int:
            nonlocal id_cur
            id_cur += 1
            return id_cur

        def h_alloc2() -> tuple[int, int]:
            nonlocal h_rid
            a, b = h_rid, h_rid + 1
            h_rid += 2
            return a, b

        def h_ve(parent_rid: int, name: str, classes: list[str], children: list[int]) -> int:
            r_el, r_dt = h_alloc2()
            eid = next_eid()
            el = make_ve_asset(r_el, parent_rid, eid, "UnityEngine.UIElements.VisualElement", classes, r_dt, children)
            dt = copy.deepcopy(tpl_ve_h)
            dt["rid"] = r_dt
            dt["data"]["uxmlAssetId"] = eid
            dt["data"]["name"] = name
            dt["data"]["name_UxmlAttributeFlags"] = 1
            dt["data"]["pickingMode"] = 1
            dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
            h_added.extend([el, dt])
            return r_el

        def h_div(parent_rid: int, name: str) -> int:
            r_el, r_dt = h_alloc2()
            eid = next_eid()
            el = copy.deepcopy(tpl_div_el)
            el["rid"] = r_el
            el["data"]["m_Id"] = eid
            el["data"]["m_Parent"] = {"rid": parent_rid}
            el["data"]["m_Children"] = []
            el["data"]["m_RuleIndex"] = -1
            el["data"]["m_Classes"] = ["fea-hdr-div", "align-self-stretch"]
            el["data"]["m_SerializedData"] = {"rid": r_dt}
            dt = copy.deepcopy(tpl_div_dt)
            dt["rid"] = r_dt
            dt["data"]["uxmlAssetId"] = eid
            dt["data"]["name"] = name
            dt["data"]["name_UxmlAttributeFlags"] = 1
            h_added.extend([el, dt])
            return r_el

        def h_sitext_tid(parent_rid: int, tid: int, fallback: str, classes: list[str]) -> int:
            r_el, r_dt = h_alloc2()
            eid = next_eid()
            el, dt = make_sitext_tid_pair(r_el, r_dt, parent_rid, eid, tid, fallback, classes)
            h_added.extend([el, dt])
            return r_el

        def h_sitext_direct(parent_rid: int, path: str, classes: list[str]) -> int:
            r_el, r_dt = h_alloc2()
            eid = next_eid()
            el = make_ve_asset(r_el, parent_rid, eid, "SI.Bindable.SIText", classes, r_dt, [])
            dt = copy.deepcopy(tpl_sitext)
            dt["rid"] = r_dt
            dt["data"]["uxmlAssetId"] = eid
            dt["data"]["pickingMode"] = 1
            dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
            dt["data"]["text"] = ""
            dt["data"]["text_UxmlAttributeFlags"] = 0
            dt["data"]["TextBinding"] = {
                "m_kind": 1,
                "m_direct": {"Path": {"m_path": path}, "Nullable": 0},
                "m_visualFunction": {
                    "m_target": {"m_guid": ""},
                    "m_inputs": {"m_variable": {"m_argumentBytes": []}},
                    "m_outputs": {"m_variable": {"m_argumentBytes": []}},
                },
            }
            dt["data"]["TextBinding_UxmlAttributeFlags"] = 1
            h_added.extend([el, dt])
            return r_el

        def h_fac_row(parent_rid: int, name: str, lbl_tid: int, lbl_fb: str, num_path: str, star_path: str, copy_tb_from: dict | None = None) -> int:
            r_row = h_ve(parent_rid, name, ["fea-hdr-fac-row"], [])
            if copy_tb_from is not None:
                r_lbl, r_ldt = h_alloc2()
                eid_l = next_eid()
                lbl_el = make_ve_asset(r_lbl, r_row, eid_l, "SI.Bindable.SIText", ["fea-hdr-fac-lbl"], r_ldt, [])
                lbl_dt = copy.deepcopy(copy_tb_from)
                lbl_dt["rid"] = r_ldt
                lbl_dt["data"]["uxmlAssetId"] = eid_l
                lbl_dt["data"]["m_Classes"] = ["fea-hdr-fac-lbl"] if "m_Classes" in lbl_dt["data"] else lbl_dt["data"].get("m_Classes")
                lbl_dt["data"]["pickingMode"] = 1
                lbl_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
                h_added.extend([lbl_el, lbl_dt])
            else:
                r_lbl = h_sitext_tid(r_row, lbl_tid, lbl_fb, ["fea-hdr-fac-lbl"])
            r_num = h_sitext_direct(r_row, num_path, ["fea-hdr-fac-num"])

            r_srem, r_srem_dt = h_alloc2()
            r_stpl, r_stpl_dt = h_alloc2()
            eid_sr = next_eid()
            eid_st = next_eid()
            srem_el = make_ve_asset(
                r_srem, r_row, eid_sr, "SI.Bindable.BindingRemapper", ["fea-hdr-fac-stars"], r_srem_dt, [r_stpl]
            )
            srem_dt = copy.deepcopy(g_tpl_remapper)
            srem_dt["rid"] = r_srem_dt
            srem_dt["data"]["uxmlAssetId"] = eid_sr
            srem_dt["data"]["name"] = f"{name}-stars-remap"
            srem_dt["data"]["name_UxmlAttributeFlags"] = 1
            srem_dt["data"]["pickingMode"] = 1
            srem_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
            srem_dt["data"]["Mappings"] = [{
                "m_serialisedType": 0,
                "from": "starrating",
                "to": {"m_path": star_path},
                "type": {"id": 1398035015},
            }]
            srem_dt["data"]["Mappings_UxmlAttributeFlags"] = 1

            stpl_el = copy.deepcopy(tpl_tmpl_el)
            stpl_el["rid"] = r_stpl
            stpl_el["data"]["m_Id"] = eid_st
            stpl_el["data"]["m_Parent"] = {"rid": r_srem}
            stpl_el["data"]["m_Children"] = []
            stpl_el["data"]["m_RuleIndex"] = -1
            stpl_el["data"]["m_Classes"] = ["fea-hdr-fac-stars-tpl"]
            stpl_el["data"]["m_SerializedData"] = {"rid": r_stpl_dt}
            stpl_el["data"]["m_TemplateAlias"] = "stats-star-ratings"
            stpl_dt = copy.deepcopy(tpl_tmpl_data)
            stpl_dt["rid"] = r_stpl_dt
            stpl_dt["data"]["uxmlAssetId"] = eid_st
            stpl_dt["data"]["pickingMode"] = 1
            stpl_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
            stpl_dt["data"]["templateId"] = "stats-star-ratings"
            stpl_dt["data"]["templateId_UxmlAttributeFlags"] = 1
            h_added.extend([srem_el, srem_dt, stpl_el, stpl_dt])

            next(r for r in h_added if r["rid"] == r_row)["data"]["m_Children"] = [
                {"rid": r_lbl}, {"rid": r_num}, {"rid": r_srem}
            ]
            return r_row

        # 2x2 Star-Rated Facilities Grid
        r_fac_grid = h_ve(1013, "fea-hdr-fac-grid", ["fea-hdr-fac-grid"], [])
        r_col1 = h_ve(r_fac_grid, "fea-hdr-fac-col-1", ["fea-hdr-fac-col"], [])
        r_tr_row = h_fac_row(r_col1, "fea-hdr-fac-train", 41915, "Training Facilities", "club.TrainingFacilityRating.Rating", "club.TrainingFacilityRating.FacilityStarRange")
        r_yt_row = h_fac_row(r_col1, "fea-hdr-fac-youth", 41916, "Youth Facilities", "club.YouthFacilityRating.Rating", "club.YouthFacilityRating.FacilityStarRange")
        next(r for r in h_added if r["rid"] == r_col1)["data"]["m_Children"] = [{"rid": r_tr_row}, {"rid": r_yt_row}]

        # Right stack wrapped in BindingRemapper(Team -> club.MainTeam) for Academy Coaching[%team#1-hidden]
        r_team_rem, r_team_rem_dt = h_alloc2()
        eid_tr = next_eid()
        trem_el = make_ve_asset(
            r_team_rem, r_fac_grid, eid_tr, "SI.Bindable.BindingRemapper", ["fea-hdr-fac-col"], r_team_rem_dt, []
        )
        trem_dt = copy.deepcopy(g_tpl_remapper)
        trem_dt["rid"] = r_team_rem_dt
        trem_dt["data"]["uxmlAssetId"] = eid_tr
        trem_dt["data"]["name"] = "fea-hdr-fac-team-remap"
        trem_dt["data"]["name_UxmlAttributeFlags"] = 1
        trem_dt["data"]["pickingMode"] = 1
        trem_dt["data"]["pickingMode_UxmlAttributeFlags"] = 1
        trem_dt["data"]["Mappings"] = [{
            "m_serialisedType": 0,
            "from": "Team",
            "to": {"m_path": "club.MainTeam"},
            "type": {"id": 1145176088},
        }]
        trem_dt["data"]["Mappings_UxmlAttributeFlags"] = 1
        h_added.extend([trem_el, trem_dt])

        youth_env_by = {r["rid"]: r for r in youth_env_donor["references"]["RefIds"]}
        r_jc_row = h_fac_row(
            r_team_rem, "fea-hdr-fac-jc", 27509, "Junior Coaching",
            "club.YouthCoaching", "club.MainTeam.YouthCoachingStars",
            copy_tb_from=youth_env_by[1043],
        )
        r_yr_row = h_fac_row(
            r_team_rem, "fea-hdr-fac-yr", 41918, "Youth Recruitment",
            "club.YouthRecruitment", "club.MainTeam.YouthRecruitmentStars",
        )
        trem_el["data"]["m_Children"] = [{"rid": r_jc_row}, {"rid": r_yr_row}]
        next(r for r in h_added if r["rid"] == r_fac_grid)["data"]["m_Children"] = [{"rid": r_col1}, {"rid": r_team_rem}]
        r_fac_div = h_div(1013, "fea-hdr-fac-div")

        # Squad Personality + Finances meta items
        r_pers = h_ve(1013, "fea-hdr-personality", ["fea-hdr-meta-item"], [])
        r_pers_l = h_sitext_tid(r_pers, 1263, "Squad Personality", ["body-sm-regular", "global-text-secondary", "margin-bottom-global-gap-small", "content-no-wrap"])
        r_pers_v = h_sitext_direct(r_pers, "club.SquadPersonality", ["body-md-regular", "global-text-primary", "content-no-wrap"])
        next(r for r in h_added if r["rid"] == r_pers)["data"]["m_Children"] = [{"rid": r_pers_l}, {"rid": r_pers_v}]
        r_pers_div = h_div(1013, "fea-hdr-pers-div")

        r_fin_div = h_div(1013, "fea-hdr-fin-div")
        r_fin = h_ve(1013, "fea-hdr-finances", ["fea-hdr-meta-item"], [])
        r_fin_l = h_sitext_tid(r_fin, 41700, "Finances", ["body-sm-regular", "global-text-secondary", "margin-bottom-global-gap-small", "content-no-wrap"])
        r_fin_v = h_sitext_direct(r_fin, "club.FinancialStatus.DisplayValue", ["body-md-regular", "global-text-primary", "content-no-wrap"])
        next(r for r in h_added if r["rid"] == r_fin)["data"]["m_Children"] = [{"rid": r_fin_l}, {"rid": r_fin_v}]

        strip_kids = by_rid[1013]["data"]["m_Children"]
        strip_kids.insert(0, {"rid": r_fac_div})
        strip_kids.insert(0, {"rid": r_fac_grid})
        idx_pro = next(i for i, c in enumerate(strip_kids) if c["rid"] == 1021)
        strip_kids.insert(idx_pro + 1, {"rid": r_pers})
        strip_kids.insert(idx_pro + 2, {"rid": r_pers_div})
        idx_opp = next(i for i, c in enumerate(strip_kids) if c["rid"] == 1028)
        strip_kids.insert(idx_opp, {"rid": r_fin_div})
        strip_kids.insert(idx_opp + 1, {"rid": r_fin})

        refs.extend(h_added)
        refs.sort(key=lambda r: r["rid"])
        validate_vta_refids(tt, "ClubSiteHeaderTemplate(pre-save)")

    patch_club_site_header(g_trees[PID_CLUB_SITE_HEADER], donor_trees[PID_DONOR_YOUTH_ENV])
    g_objs[PID_CLUB_SITE_HEADER].save_typetree(g_trees[PID_CLUB_SITE_HEADER])

    # --- In-match position cell: a player face next to the shirt ---
    # The cell exposes a `Player` element and a `Shirt` fitter. The face is the
    # PersonPicture TemplateAsset cloned from another object of the same bundle
    # together with its FULL reference closure (m_Children, m_SerializedData,
    # m_SlotUsages, m_AttributeOverrides, m_SerializedDataOverride and every
    # other rid field), so no cloned record points into the donor document.
    def patch_match_face(
        tt: dict,
        donor: dict,
        id_base: int,
        person_path: str = "Position.matchplayer.person",
        anchor_rid: int | None = None,
        kit_child_override: int | None = None,
        slot_class: str = "fea-formation-face-slot",
        strip_classes: bool = False,
    ) -> None:
        refs = tt["references"]["RefIds"]
        by_rid = {r["rid"]: r for r in refs}
        shirt_el = by_rid.get(anchor_rid) if anchor_rid is not None else None
        if shirt_el is None:
            for r in refs:
                if (r.get("type") or {}).get("class") != "VisualElementAsset":
                    continue
                sd = (r.get("data") or {}).get("m_SerializedData") or {}
                dt = by_rid.get(sd.get("rid"))
                if dt is not None and (dt.get("data") or {}).get("name") == "Shirt":
                    shirt_el = r
                    break
        assert shirt_el is not None, "Shirt element not found in the in-match cell"

        shirt_el["data"]["m_RuleIndex"] = -1
        if slot_class not in shirt_el["data"]["m_Classes"]:
            shirt_el["data"]["m_Classes"].append(slot_class)
        if strip_classes and "fea-strip-face-slot" not in shirt_el["data"]["m_Classes"]:
            shirt_el["data"]["m_Classes"].append("fea-strip-face-slot")

        kit_child_rid = kit_child_override if anchor_rid is not None else None
        if kit_child_rid is None:
            for c in shirt_el["data"]["m_Children"]:
                c_rec = by_rid.get(c["rid"])
                if not c_rec:
                    continue
                for gc in (c_rec.get("data") or {}).get("m_Children") or []:
                    gc_rec = by_rid.get(gc["rid"])
                    gc_sd = by_rid.get(((gc_rec or {}).get("data") or {}).get("m_SerializedData", {}).get("rid"))
                    if gc_sd and "FMTacticsShirt" in (gc_sd.get("type") or {}).get("class", ""):
                        kit_child_rid = c["rid"]
                        break
                if kit_child_rid is not None:
                    break
        assert kit_child_rid is not None, "FMTacticsShirt wrapper not found in TacticsMatchPositionFilled"
        if strip_classes:
            kit_rec = by_rid.get(kit_child_rid)
            if kit_rec is not None and "fea-strip-kit" not in kit_rec["data"]["m_Classes"]:
                kit_rec["data"]["m_Classes"].append("fea-strip-kit")

        donor_by = {r["rid"]: r for r in donor["references"]["RefIds"]}

        def donor_data_name(record) -> str | None:
            sd = (record.get("data") or {}).get("m_SerializedData") or {}
            return ((donor_by.get(sd.get("rid")) or {}).get("data") or {}).get("name")

        # The donor's PersonIcon ComponentElement owns BOTH the runtime
        # BindingRemapper component and the PersonPicture template. Cloning
        # only the template left the picture without a `person` binding.
        person_icon = next(
            r
            for r in donor_by.values()
            if (r.get("type") or {}).get("class") == "VisualElementAsset"
            and donor_data_name(r) == "PersonIcon"
        )
        template = next(
            donor_by[c["rid"]]
            for c in person_icon["data"]["m_Children"]
            if (donor_by[c["rid"]].get("type") or {}).get("class") == "TemplateAsset"
            and (donor_by[c["rid"]].get("data") or {}).get("m_TemplateAlias") == "PersonPicture"
        )

        next_rid = max(r["rid"] for r in refs) + 40

        def new_rid() -> int:
            nonlocal next_rid
            value = next_rid
            next_rid += 1
            return value

        def closure_rids(value) -> list[int]:
            """Every rid a record depends on except its back-pointer parent."""
            out: list[int] = []
            if isinstance(value, dict):
                for key, item in value.items():
                    if key == "m_Parent":
                        continue
                    if key == "rid" and isinstance(item, int):
                        out.append(item)
                    else:
                        out.extend(closure_rids(item))
            elif isinstance(value, list):
                for item in value:
                    out.extend(closure_rids(item))
            return out

        order: list[int] = []
        seen: set[int] = set()
        stack = [person_icon["rid"]]
        while stack:
            rid = stack.pop()
            if rid in seen or rid not in donor_by:
                continue
            seen.add(rid)
            order.append(rid)
            stack.extend(closure_rids(donor_by[rid].get("data") or {}))

        rid_map = {rid: new_rid() for rid in order}
        root_rid = rid_map[person_icon["rid"]]

        def rewrite(value, is_root: bool):
            if isinstance(value, dict):
                out = {}
                for key, item in value.items():
                    if key == "rid" and isinstance(item, int):
                        if item in rid_map:
                            out[key] = rid_map[item]
                        elif is_root:
                            # The template's parent becomes the Player element.
                            out[key] = shirt_el["rid"]
                        else:
                            out[key] = root_rid
                    else:
                        out[key] = rewrite(item, is_root)
                return out
            if isinstance(value, list):
                return [rewrite(item, is_root) for item in value]
            return value

        cloned: list[dict] = []
        for rid in order:
            record = copy.deepcopy(donor_by[rid])
            record["rid"] = rid_map[rid]
            record["data"] = rewrite(record.get("data") or {}, is_root=(rid == person_icon["rid"]))
            # m_RuleIndex points into THIS document's inline stylesheet. The
            # donor's index would apply an unrelated rule here (wrong size or
            # alignment), so the clone starts without an inline rule.
            if "m_RuleIndex" in record["data"]:
                record["data"]["m_RuleIndex"] = -1
            cloned.append(record)
        refs.extend(cloned)

        # A TemplateContainer only resolves when the document declares the
        # template as a using. The target document had none, so the cloned
        # PersonPicture was never instantiated.
        known_usings = {u.get("alias") for u in tt.get("m_Usings") or []}
        for using in donor.get("m_Usings") or []:
            if using.get("alias") not in known_usings:
                tt.setdefault("m_Usings", []).append(copy.deepcopy(using))
                known_usings.add(using.get("alias"))

        root = next(r for r in cloned if r["rid"] == root_rid)
        if "fea-match-face" not in root["data"]["m_Classes"]:
            root["data"]["m_Classes"].append("fea-match-face")
        if strip_classes and "fea-strip-face" not in root["data"]["m_Classes"]:
            root["data"]["m_Classes"].append("fea-strip-face")
        root["data"]["m_Parent"] = {"rid": shirt_el["rid"]}

        # Rename the cloned ComponentElement data so the skin can target it.
        root_sd = (root["data"].get("m_SerializedData") or {}).get("rid")
        if root_sd is not None:
            for record in cloned:
                if record["rid"] == root_sd:
                    record["data"]["name"] = "fea-match-face"
                    record["data"]["name_UxmlAttributeFlags"] = 1

        # The donor hides parts of the template with `const.False` overrides.
        # The face must be visible here, so the clone keeps the template's own
        # defaults instead of the donor's visibility state.
        tpl = next(r for r in cloned if r["rid"] == rid_map[template["rid"]])
        if "fea-match-face" not in tpl["data"]["m_Classes"]:
            tpl["data"]["m_Classes"].append("fea-match-face")
        if strip_classes and "fea-strip-face" not in tpl["data"]["m_Classes"]:
            tpl["data"]["m_Classes"].append("fea-strip-face")
        tpl["data"]["m_SerializedDataOverride"] = []
        tpl["data"]["m_AttributeOverrides"] = []
        tpl["data"]["m_SlotUsages"] = []
        for record in cloned:
            if (record.get("type") or {}).get("class") == "TemplateContainer/UxmlSerializedData":
                record["data"]["name"] = "fea-match-face"
                record["data"]["name_UxmlAttributeFlags"] = 1

        # The cell's data context exposes `Position.matchplayer.person` (the
        # Name text binds `Position.matchplayer.person.ShirtName`). The
        # PersonPicture template asks for `person`, so the cloned remapper - a
        # real BindingRemapper component, not only the UXML object - must
        # translate that name. Without it the template has no portrait.
        for record in cloned:
            data = record.get("data") or {}
            for mapping in data.get("Mappings") or []:
                if mapping.get("from") == "person":
                    mapping["to"]["m_path"] = person_path
            for prop in data.get("m_Properties") or []:
                if prop.get("name") == "mappings" and str(prop.get("value", "")).startswith("person:"):
                    prop["value"] = f"person:{person_path}:person"

        # Remap cloned element IDs deterministically from id_base before checking uniqueness.
        cloned_rids = set(rid_map.values())
        existing_ids: set[int] = set()
        for record in refs:
            if record["rid"] in cloned_rids:
                continue
            for key, value in (record.get("data") or {}).items():
                if key in ("m_Id", "uxmlAssetId", "m_ParentId") and isinstance(value, int):
                    existing_ids.add(value)

        id_map: dict[int, int] = {}
        next_elem_id = id_base
        for record in cloned:
            data = record.get("data") or {}
            for key in ("m_Id", "uxmlAssetId", "m_ParentId"):
                val = data.get(key)
                if isinstance(val, int) and val != 0:
                    if val not in id_map:
                        while next_elem_id in existing_ids:
                            next_elem_id += 1
                        id_map[val] = next_elem_id
                        existing_ids.add(next_elem_id)
                        next_elem_id += 1
                    data[key] = id_map[val]

        shirt_kids = shirt_el["data"]["m_Children"]
        k_idx = next(i for i, c in enumerate(shirt_kids) if c["rid"] == kit_child_rid)
        shirt_kids[k_idx] = {"rid": root_rid}

    patch_match_face(
        g_trees[PID_MATCH_POS_FILLED],
        g_trees[PID_MATCH_FACE_DONOR],
        710278000,
        person_path="Position.matchplayer.person",
    )
    g_objs[PID_MATCH_POS_FILLED].save_typetree(g_trees[PID_MATCH_POS_FILLED])

    patch_match_face(
        g_trees[PID_PAST_MATCH_POS_FILLED],
        g_trees[PID_MATCH_FACE_DONOR],
        710278500,
        person_path="Position.player",
    )
    g_objs[PID_PAST_MATCH_POS_FILLED].save_typetree(g_trees[PID_PAST_MATCH_POS_FILLED])

    # Substitutes bench row: the row's BindingRemapper already exposes
    # `person` -> `row.person`, so the cloned PersonPicture binds without a new
    # data path. Replacing the FMTacticsShirt child removes the 2D kit layer.
    patch_match_face(
        g_trees[PID_TEAM_FORM_SUBS_ROW],
        g_trees[PID_MATCH_FACE_DONOR],
        710279000,
        person_path="row.person",
        anchor_rid=1004,
        kit_child_override=1011,
        slot_class="fea-subs-face-slot",
        strip_classes=True,
    )
    g_objs[PID_TEAM_FORM_SUBS_ROW].save_typetree(g_trees[PID_TEAM_FORM_SUBS_ROW])

    wts_gl = load_wts_vta_trees(
        VANILLA_GLOBAL_BUNDLE,
        GLOBAL_BUNDLE_NAME,
        (PID_REPORT_PLAYER_BANNER_MAX, PID_ATTRIBUTES_TABLE_TEMPLATE),
    )
    g_trees[PID_REPORT_PLAYER_BANNER_MAX] = enhance_wts_player_banner_vta(wts_gl[PID_REPORT_PLAYER_BANNER_MAX])
    validate_vta_refids(g_trees[PID_REPORT_PLAYER_BANNER_MAX], "report-player-banner-max(pre-save)")
    g_objs[PID_REPORT_PLAYER_BANNER_MAX].save_typetree(g_trees[PID_REPORT_PLAYER_BANNER_MAX])

    g_trees[PID_ATTRIBUTES_TABLE_TEMPLATE] = wts_gl[PID_ATTRIBUTES_TABLE_TEMPLATE]
    validate_vta_refids(g_trees[PID_ATTRIBUTES_TABLE_TEMPLATE], "AttributesTableTemplate(pre-save)")
    g_objs[PID_ATTRIBUTES_TABLE_TEMPLATE].save_typetree(g_trees[PID_ATTRIBUTES_TABLE_TEMPLATE])

    # Loading screen brand overlay only (IntroPanelBackground brand removed).
    patch_brand_overlay(
        g_trees[PID_LOADING_SCREEN],
        "LoadingScreen",
        1001,
        "fea-loading-brand",
        ["fea-loading-brand"],
        710282002,
    )
    g_objs[PID_LOADING_SCREEN].save_typetree(g_trees[PID_LOADING_SCREEN])

    patched_global_bytes = env_glob.file.save(packer="lz4")
    verify_glob = UnityPy.load(patched_global_bytes)
    global_meta = [
        (PID_CAL_CARD_MAX, "CalendarFixtureCard_MaxRes"),
        (PID_CAL_CARD_MIN, "CalendarFixtureCard_MinRes"),
        (PID_CLUB_SITE_HEADER, "ClubSiteHeaderTemplate"),
        (PID_MATCH_POS_FILLED, "TacticsMatchPositionFilled"),
        (PID_PAST_MATCH_POS_FILLED, "TacticsPastMatchPositionFilled"),
        (PID_TEAM_FORM_SUBS_ROW, "TeamFormationSubsRow"),
        (PID_REPORT_PLAYER_BANNER_MAX, "report-player-banner-max"),
        (PID_ATTRIBUTES_TABLE_TEMPLATE, "AttributesTableTemplate"),
        (PID_LOADING_SCREEN, "LoadingScreen"),
    ]
    global_patches = []
    for pid, expected_name in global_meta:
        found = next((o for o in verify_glob.objects if o.type.name == "MonoBehaviour" and o.path_id == pid), None)
        assert found is not None, f"Reload missing {expected_name}"
        vt = found.read_typetree()
        assert vt["m_Name"] == expected_name
        patched_raw = bytes(found.get_raw_data())
        orig_raw = g_orig_raws[pid]
        assert patched_raw != orig_raw, f"{expected_name} did not change"
        ops = make_delta(orig_raw, patched_raw)
        assert apply_delta(orig_raw, ops) == patched_raw, f"Delta verification failed for {expected_name}"
        ins = sum(len(base64.b64decode(o["data"])) for o in ops if o["op"] == "insert")
        total_inserted += ins
        orig_sha = hashlib.sha256(orig_raw).hexdigest()
        patched_sha = hashlib.sha256(patched_raw).hexdigest()
        print(f"[OK] {expected_name}: {len(orig_raw)} -> {len(patched_raw)} bytes (+{ins} inserted bytes, {len(ops)} ops)")
        global_patches.append({
            "assetName": expected_name,
            "pathId": pid,
            "originalSha256": orig_sha,
            "patchedSha256": patched_sha,
            "originalSize": len(orig_raw),
            "patchedSize": len(patched_raw),
            "ops": ops,
        })

    # --- Match bundle: GoalScoredPopup Clean White (portrait + season meta) ---
    assert VANILLA_MATCH_BUNDLE.exists(), f"Missing vanilla match bundle: {VANILLA_MATCH_BUNDLE}"
    env_match = UnityPy.load(str(VANILLA_MATCH_BUNDLE))
    m_obj = next(
        (o for o in env_match.objects if o.type.name == "MonoBehaviour" and o.path_id == PID_GOAL_SCORED_POPUP),
        None,
    )
    assert m_obj is not None, f"Missing GoalScoredPopup ({PID_GOAL_SCORED_POPUP}) in match bundle"
    m_orig_raw = bytes(m_obj.get_raw_data())
    m_tree = m_obj.read_typetree()
    assert m_tree["m_Name"] == "GoalScoredPopup"
    team_icon_donor = next(
        (o.read_typetree() for o in env_glob.objects if o.type.name == "MonoBehaviour" and o.path_id == -1738903774196787750),
        None,
    )
    assert team_icon_donor is not None and team_icon_donor.get("m_Name") == "TeamIcon32px", "Missing TeamIcon32px donor"

    def patch_goal_scored_popup(tt: dict, face_donor: dict, crest_donor: dict, id_base: int = 710295000) -> None:
        refs = tt["references"]["RefIds"]
        by_rid = {r["rid"]: r for r in refs}

        def add_cls(rid: int, *new_classes: str) -> None:
            rec = by_rid[rid]
            d = rec["data"]
            if "m_RuleIndex" in d:
                d["m_RuleIndex"] = -1
            cls_list = list(d.get("m_Classes") or [])
            for c in new_classes:
                if c not in cls_list:
                    cls_list.append(c)
            d["m_Classes"] = cls_list

        # Preserve every vanilla node intact; detach inline dark/72px rules and attach .fea-cw-goal-* classes.
        add_cls(1004, "fea-cw-goal-card")
        add_cls(1006, "fea-cw-goal-stripe-wrap")
        add_cls(1009, "fea-cw-goal-stripe")
        add_cls(1014, "fea-cw-goal-stripe-decor")
        add_cls(1015, "fea-cw-goal-stripe-decor")
        add_cls(1007, "fea-cw-goal-content")
        add_cls(1011, "fea-cw-goal-body")
        add_cls(1017, "fea-cw-goal-number")
        add_cls(1018, "fea-cw-goal-scorer")
        add_cls(1019, "fea-cw-goal-icon-wrap")
        add_cls(1028, "fea-cw-goal-icon")
        add_cls(1012, "fea-cw-goal-lower")
        add_cls(1021, "fea-cw-goal-assist-switch")
        add_cls(1022, "fea-cw-goal-assist-bar")
        add_cls(1033, "fea-cw-goal-subtext")
        add_cls(1030, "fea-cw-goal-has-assist")
        add_cls(1031, "fea-cw-goal-no-assist-vis")
        add_cls(1038, "fea-cw-goal-assist-bar")
        add_cls(1043, "fea-cw-goal-subtext")
        if "m_RuleIndex" in by_rid[1036]["data"]:
            by_rid[1036]["data"]["m_RuleIndex"] = -1
        add_cls(1041, "fea-cw-goal-sameteam-switch")
        add_cls(1045, "fea-cw-goal-assist-bar")
        add_cls(1049, "fea-cw-goal-subtext")
        add_cls(1046, "fea-cw-goal-assist-bar")
        add_cls(1051, "fea-cw-goal-assist-num")
        add_cls(1052, "fea-cw-goal-assist-name")
        add_cls(1053, "fea-cw-goal-boot")

        next_rid = max(r["rid"] for r in refs) + 40
        existing_ids: set[int] = set()
        for r in refs:
            for k, v in (r.get("data") or {}).items():
                if k in ("m_Id", "uxmlAssetId", "m_ParentId") and isinstance(v, int):
                    existing_ids.add(v)
        next_elem_id = id_base

        def new_rid() -> int:
            nonlocal next_rid
            v = next_rid
            next_rid += 1
            return v

        def new_elem_id() -> int:
            nonlocal next_elem_id
            while next_elem_id in existing_ids:
                next_elem_id += 1
            v = next_elem_id
            existing_ids.add(v)
            next_elem_id += 1
            return v

        # 1) Clone PersonIcon + PersonPicture (GUID a3126e03e5bea6348ba86f23b5c5d7de, binding: person) at #RootElement start.
        donor_by = {r["rid"]: r for r in face_donor["references"]["RefIds"]}

        def donor_name(rec: dict) -> str | None:
            sd = (rec.get("data") or {}).get("m_SerializedData") or {}
            return ((donor_by.get(sd.get("rid")) or {}).get("data") or {}).get("name")

        person_icon = next(
            r
            for r in donor_by.values()
            if (r.get("type") or {}).get("class") == "VisualElementAsset" and donor_name(r) == "PersonIcon"
        )
        template = next(
            donor_by[c["rid"]]
            for c in person_icon["data"]["m_Children"]
            if (donor_by[c["rid"]].get("type") or {}).get("class") == "TemplateAsset"
            and (donor_by[c["rid"]].get("data") or {}).get("m_TemplateAlias") == "PersonPicture"
        )

        def closure_rids(value) -> list[int]:
            out: list[int] = []
            if isinstance(value, dict):
                for key, item in value.items():
                    if key == "m_Parent":
                        continue
                    if key == "rid" and isinstance(item, int):
                        out.append(item)
                    else:
                        out.extend(closure_rids(item))
            elif isinstance(value, list):
                for item in value:
                    out.extend(closure_rids(item))
            return out

        order: list[int] = []
        seen: set[int] = set()
        stack = [person_icon["rid"]]
        while stack:
            rid = stack.pop()
            if rid in seen or rid not in donor_by:
                continue
            seen.add(rid)
            order.append(rid)
            stack.extend(closure_rids(donor_by[rid].get("data") or {}))

        rid_map = {rid: new_rid() for rid in order}
        face_root_rid = rid_map[person_icon["rid"]]

        def rewrite(value, is_root: bool):
            if isinstance(value, dict):
                out = {}
                for key, item in value.items():
                    if key == "rid" and isinstance(item, int):
                        if item in rid_map:
                            out[key] = rid_map[item]
                        elif is_root:
                            out[key] = 1004
                        else:
                            out[key] = face_root_rid
                    else:
                        out[key] = rewrite(item, is_root)
                return out
            if isinstance(value, list):
                return [rewrite(item, is_root) for item in value]
            return value

        cloned_face: list[dict] = []
        id_map: dict[int, int] = {}
        for rid in order:
            record = copy.deepcopy(donor_by[rid])
            record["rid"] = rid_map[rid]
            record["data"] = rewrite(record.get("data") or {}, is_root=(rid == person_icon["rid"]))
            if "m_RuleIndex" in record["data"]:
                record["data"]["m_RuleIndex"] = -1
            for key in ("m_Id", "uxmlAssetId", "m_ParentId"):
                val = record["data"].get(key)
                if isinstance(val, int) and val != 0:
                    if val not in id_map:
                        id_map[val] = new_elem_id()
                    record["data"][key] = id_map[val]
            cloned_face.append(record)

        known_usings = {u.get("alias") for u in tt.get("m_Usings") or []}
        for using in face_donor.get("m_Usings") or []:
            if using.get("alias") not in known_usings:
                tt.setdefault("m_Usings", []).append(copy.deepcopy(using))
                known_usings.add(using.get("alias"))

        face_root = next(r for r in cloned_face if r["rid"] == face_root_rid)
        face_root["data"]["m_Parent"] = {"rid": 1004}
        face_root["data"]["m_Classes"] = ["fea-cw-goal-face"]
        face_root_sd = (face_root["data"].get("m_SerializedData") or {}).get("rid")
        for record in cloned_face:
            if record["rid"] == face_root_sd:
                record["data"]["name"] = "fea-cw-goal-face"
                record["data"]["name_UxmlAttributeFlags"] = 1

        face_tpl = next(r for r in cloned_face if r["rid"] == rid_map[template["rid"]])
        face_tpl["data"]["m_Classes"] = ["fea-cw-goal-face-pic"]
        face_tpl["data"]["m_SerializedDataOverride"] = []
        face_tpl["data"]["m_AttributeOverrides"] = []
        face_tpl["data"]["m_SlotUsages"] = []
        for record in cloned_face:
            if (record.get("type") or {}).get("class") == "TemplateContainer/UxmlSerializedData":
                record["data"]["name"] = "fea-cw-goal-face-pic"
                record["data"]["name_UxmlAttributeFlags"] = 1

        for record in cloned_face:
            data = record.get("data") or {}
            for mapping in data.get("Mappings") or []:
                if mapping.get("from") == "person":
                    mapping["to"]["m_path"] = "person"
            for prop in data.get("m_Properties") or []:
                if prop.get("name") == "mappings" and str(prop.get("value", "")).startswith("person:"):
                    prop["value"] = "person:person:person"

        refs.extend(cloned_face)
        orig_root_children = list(by_rid[1004]["data"]["m_Children"])

        # 1b) Build Team-bound .fea-cw-goal-crest (36x36, flex-shrink: 0, scale-to-fit) at the left of #RootElement.
        proto_ve = copy.deepcopy(by_rid[1004])
        proto_ve_sd = copy.deepcopy(by_rid[1008])
        proto_sw = copy.deepcopy(by_rid[1012])
        proto_sw_sd = copy.deepcopy(by_rid[1023])
        proto_vis = copy.deepcopy(by_rid[1031])
        proto_vis_sd = copy.deepcopy(by_rid[1039])
        proto_txt = copy.deepcopy(by_rid[1017])
        proto_txt_sd = copy.deepcopy(by_rid[1026])

        def spawn_ve(parent_rid: int, name: str, classes: list[str]) -> int:
            el_rid = new_rid()
            sd_rid = new_rid()
            uid = new_elem_id()
            el = copy.deepcopy(proto_ve)
            el["rid"] = el_rid
            el["data"]["m_Id"] = uid
            el["data"]["m_Parent"] = {"rid": parent_rid}
            el["data"]["m_Children"] = []
            el["data"]["m_RuleIndex"] = -1
            el["data"]["m_Classes"] = list(classes)
            el["data"]["m_SerializedData"] = {"rid": sd_rid}
            sd = copy.deepcopy(proto_ve_sd)
            sd["rid"] = sd_rid
            sd["data"]["uxmlAssetId"] = uid
            sd["data"]["name"] = name
            sd["data"]["name_UxmlAttributeFlags"] = 1 if name else 0
            refs.extend([el, sd])
            by_rid[el_rid] = el
            by_rid[sd_rid] = sd
            return el_rid

        crest_rid = spawn_ve(1004, "fea-cw-goal-crest", ["fea-cw-goal-crest"])
        cdonor_by = {r["rid"]: r for r in crest_donor["references"]["RefIds"]}
        crest_expect = cdonor_by[1001]
        crest_branch_roots = [c["rid"] for c in crest_expect["data"]["m_Children"]]  # [1002 ClubVisible, 1003 NationVisible]

        c_order: list[int] = []
        c_seen: set[int] = set()
        c_stack = list(reversed(crest_branch_roots))
        while c_stack:
            crid = c_stack.pop()
            if crid in c_seen or crid not in cdonor_by:
                continue
            c_seen.add(crid)
            c_order.append(crid)
            c_stack.extend(closure_rids(cdonor_by[crid].get("data") or {}))

        c_rid_map = {crid: new_rid() for crid in c_order}

        def rewrite_crest(value, is_branch_root: bool):
            if isinstance(value, dict):
                out = {}
                for key, item in value.items():
                    if key == "rid" and isinstance(item, int):
                        if item in c_rid_map:
                            out[key] = c_rid_map[item]
                        elif is_branch_root:
                            out[key] = crest_rid
                        else:
                            out[key] = item
                    else:
                        out[key] = rewrite_crest(item, is_branch_root)
                return out
            if isinstance(value, list):
                return [rewrite_crest(item, is_branch_root) for item in value]
            return value

        cloned_crest: list[dict] = []
        c_id_map: dict[int, int] = {}
        for crid in c_order:
            crec = copy.deepcopy(cdonor_by[crid])
            crec["rid"] = c_rid_map[crid]
            crec["data"] = rewrite_crest(crec.get("data") or {}, is_branch_root=(crid in crest_branch_roots))
            if "m_RuleIndex" in crec["data"]:
                crec["data"]["m_RuleIndex"] = -1
            for key in ("m_Id", "uxmlAssetId", "m_ParentId"):
                val = crec["data"].get(key)
                if isinstance(val, int) and val != 0:
                    if val not in c_id_map:
                        c_id_map[val] = new_elem_id()
                    crec["data"][key] = c_id_map[val]

            rclass = (crec.get("type") or {}).get("class", "")
            if rclass == "VisualElementAsset":
                crec["data"]["m_Classes"] = ["fea-cw-goal-crest-slot"]
                if crid in crest_branch_roots:
                    crec["data"]["m_Parent"] = {"rid": crest_rid}
            elif rclass == "TemplateAsset":
                crec["data"]["m_Classes"] = ["fea-cw-goal-crest-img"]
                crec["data"]["m_SerializedDataOverride"] = []
                crec["data"]["m_AttributeOverrides"] = []
                crec["data"]["m_SlotUsages"] = []

            # Bind cleanly to `team` (mapped by GoalScoredPopup rid=1002/1005: team -> match.MatchTeam)
            bobj = (crec["data"].get("Binding") or {}).get("m_direct", {}).get("Path", {})
            if isinstance(bobj, dict) and str(bobj.get("m_path", "")).startswith("Team."):
                bobj["m_path"] = "team." + bobj["m_path"][5:]
            for mp in crec["data"].get("Mappings") or []:
                to_obj = mp.get("to") or {}
                if str(to_obj.get("m_path", "")).startswith("Team."):
                    to_obj["m_path"] = "team." + to_obj["m_path"][5:]

            cloned_crest.append(crec)

        for using in crest_donor.get("m_Usings") or []:
            if using.get("alias") not in known_usings:
                tt.setdefault("m_Usings", []).append(copy.deepcopy(using))
                known_usings.add(using.get("alias"))

        refs.extend(cloned_crest)
        by_rid[crest_rid]["data"]["m_Children"] = [{"rid": c_rid_map[r]} for r in crest_branch_roots]
        by_rid[1004]["data"]["m_Children"] = [{"rid": crest_rid}, {"rid": face_root_rid}] + orig_root_children

        # 2) Build isowngoal-controlled .fea-cw-goal-meta directly below #Body (inside #Content rid=1007).

        def spawn_direct_sitext(parent_rid: int, name: str, classes: list[str], binding_path: str, debug_txt: str) -> int:
            el_rid = new_rid()
            sd_rid = new_rid()
            uid = new_elem_id()
            el = copy.deepcopy(proto_txt)
            el["rid"] = el_rid
            el["data"]["m_Id"] = uid
            el["data"]["m_Parent"] = {"rid": parent_rid}
            el["data"]["m_Children"] = []
            el["data"]["m_RuleIndex"] = -1
            el["data"]["m_Classes"] = list(classes)
            el["data"]["m_SerializedData"] = {"rid": sd_rid}
            sd = copy.deepcopy(proto_txt_sd)
            sd["rid"] = sd_rid
            sd["data"]["uxmlAssetId"] = uid
            sd["data"]["name"] = name
            sd["data"]["name_UxmlAttributeFlags"] = 1
            sd["data"]["DebugDisplay"] = debug_txt
            sd["data"]["DebugDisplay_UxmlAttributeFlags"] = 1
            sd["data"]["TextBinding"] = {
                "m_kind": 1,
                "m_direct": {"Path": {"m_path": binding_path}, "Nullable": 0},
                "m_visualFunction": {
                    "m_target": {"m_guid": ""},
                    "m_inputs": {"m_variable": {"m_argumentBytes": []}},
                    "m_outputs": {"m_variable": {"m_argumentBytes": []}},
                },
            }
            sd["data"]["TextBinding_UxmlAttributeFlags"] = 1
            refs.extend([el, sd])
            by_rid[el_rid] = el
            by_rid[sd_rid] = sd
            return el_rid

        sw_rid = new_rid()
        sw_sd_rid = new_rid()
        sw_uid = new_elem_id()
        sw_el = copy.deepcopy(proto_sw)
        sw_el["rid"] = sw_rid
        sw_el["data"]["m_Id"] = sw_uid
        sw_el["data"]["m_Parent"] = {"rid": 1007}
        sw_el["data"]["m_Children"] = []
        sw_el["data"]["m_RuleIndex"] = -1
        sw_el["data"]["m_Classes"] = ["fea-cw-goal-meta-switch"]
        sw_el["data"]["m_SerializedData"] = {"rid": sw_sd_rid}
        sw_sd = copy.deepcopy(proto_sw_sd)
        sw_sd["rid"] = sw_sd_rid
        sw_sd["data"]["uxmlAssetId"] = sw_uid
        sw_sd["data"]["name"] = "fea-cw-goal-meta-switch"
        sw_sd["data"]["name_UxmlAttributeFlags"] = 1
        refs.extend([sw_el, sw_sd])
        by_rid[sw_rid] = sw_el
        by_rid[sw_sd_rid] = sw_sd

        meta_rid = spawn_ve(sw_rid, "fea-cw-goal-meta", ["fea-cw-goal-meta"])
        meta_og_rid = spawn_ve(sw_rid, "fea-cw-goal-meta-empty", ["fea-cw-goal-meta-empty"])
        sw_el["data"]["m_Children"] = [{"rid": meta_rid}, {"rid": meta_og_rid}]

        goal_chip_rid = spawn_ve(meta_rid, "fea-cw-goal-chip-goals", ["fea-cw-goal-chip"])
        goal_ico_rid = spawn_ve(goal_chip_rid, "", ["game-concepts-goal-allowed_small", "fea-cw-goal-chip-icon"])
        goal_val_rid = spawn_direct_sitext(
            goal_chip_rid,
            "fea-cw-goal-season-goals",
            ["fea-cw-goal-chip-val"],
            "goalplayer.GoalsInThisCompThisSeason",
            "0",
        )
        by_rid[goal_chip_rid]["data"]["m_Children"] = [{"rid": goal_ico_rid}, {"rid": goal_val_rid}]

        apps_txt_rid = spawn_direct_sitext(
            meta_rid,
            "fea-cw-goal-season-apps",
            ["fea-cw-goal-apps"],
            "goalplayer.GoalsInAppsInThisCompThisSeason",
            "0/0",
        )

        vis_rid = new_rid()
        vis_sd_rid = new_rid()
        vis_uid = new_elem_id()
        vis_el = copy.deepcopy(proto_vis)
        vis_el["rid"] = vis_rid
        vis_el["data"]["m_Id"] = vis_uid
        vis_el["data"]["m_Parent"] = {"rid": meta_rid}
        vis_el["data"]["m_Children"] = []
        vis_el["data"]["m_RuleIndex"] = -1
        vis_el["data"]["m_Classes"] = ["fea-cw-goal-assist-vis"]
        vis_el["data"]["m_SerializedData"] = {"rid": vis_sd_rid}
        vis_sd = copy.deepcopy(proto_vis_sd)
        vis_sd["rid"] = vis_sd_rid
        vis_sd["data"]["uxmlAssetId"] = vis_uid
        vis_sd["data"]["name"] = "fea-cw-goal-assist-vis"
        vis_sd["data"]["name_UxmlAttributeFlags"] = 1
        vis_sd["data"]["InvertDirectBinding"] = 0
        vis_sd["data"]["InvertDirectBinding_UxmlAttributeFlags"] = 1
        refs.extend([vis_el, vis_sd])
        by_rid[vis_rid] = vis_el
        by_rid[vis_sd_rid] = vis_sd

        ast_chip_rid = spawn_ve(vis_rid, "fea-cw-goal-chip-assists", ["fea-cw-goal-chip", "fea-cw-goal-chip--assist"])
        ast_ico_rid = spawn_ve(ast_chip_rid, "", ["game-concepts-assist_medium", "fea-cw-goal-chip-boot"])
        ast_val_rid = spawn_direct_sitext(
            ast_chip_rid,
            "fea-cw-goal-season-assists",
            ["fea-cw-goal-chip-val"],
            "match.MatchLowerThirdPlayer2.AssistsInThisCompThisSeason",
            "0",
        )
        by_rid[ast_chip_rid]["data"]["m_Children"] = [{"rid": ast_ico_rid}, {"rid": ast_val_rid}]
        vis_el["data"]["m_Children"] = [{"rid": ast_chip_rid}]

        by_rid[meta_rid]["data"]["m_Children"] = [
            {"rid": goal_chip_rid},
            {"rid": apps_txt_rid},
            {"rid": vis_rid},
        ]

        # Insert under #Body (rid=1011) inside #Content (rid=1007): [1011, sw_rid, 1012]
        by_rid[1007]["data"]["m_Children"] = [{"rid": 1011}, {"rid": sw_rid}, {"rid": 1012}]
        refs.sort(key=lambda r: r["rid"])

    patch_goal_scored_popup(m_tree, g_trees[PID_MATCH_FACE_DONOR], team_icon_donor)
    validate_vta_refids(m_tree, "GoalScoredPopup(pre-save)")
    m_obj.save_typetree(m_tree)

    PID_MATCH_SCOREBOARD = -6243489578598291996
    sb_obj = next(
        (o for o in env_match.objects if o.type.name == "MonoBehaviour" and o.path_id == PID_MATCH_SCOREBOARD),
        None,
    )
    assert sb_obj is not None, f"Missing Scoreboard ({PID_MATCH_SCOREBOARD}) in match bundle"
    sb_orig_raw = bytes(sb_obj.get_raw_data())
    sb_tree = sb_obj.read_typetree()
    assert sb_tree["m_Name"] == "Scoreboard"

    def patch_match_scoreboard(tt: dict, id_base: int = 710296000) -> None:
        refs = tt["references"]["RefIds"]
        by_rid = {r["rid"]: r for r in refs}

        def set_classes(rid: int, classes: list[str], clear_rule: bool = True) -> None:
            d = by_rid[rid]["data"]
            if clear_rule and "m_RuleIndex" in d:
                d["m_RuleIndex"] = -1
            d["m_Classes"] = [c for c in classes if c]

        # Unlock inline rules on generic Scoreboard (#scorebar) and attach .fea-sb-* classes
        set_classes(1001, ["align-self-center-class", "fea-sb-root"])
        set_classes(1004, ["row-direction-always-normal", "fea-sb-bar"])
        set_classes(1006, ["row-direction-always-normal", "fea-sb-comp-pod"])
        set_classes(1013, ["fea-sb-comp-icon"])
        set_classes(1007, ["fea-sb-clock-pod"])
        set_classes(1015, ["row-direction-always-normal", "fea-sb-clock-row"])
        set_classes(1049, ["sitext", "fea-sb-clock-text"])
        set_classes(1050, ["sitext", "fea-sb-clock-text"])
        set_classes(1080, ["sitext", "fea-sb-et-text"])
        set_classes(1029, ["fea-sb-added-vis"])
        set_classes(1054, ["sitext", "fea-sb-added-text"])
        set_classes(1016, ["fea-sb-progress"])
        set_classes(1008, ["row-direction-always-normal", "fea-sb-match-pod"])

        # Kit primary/secondary horizontal underline bars (placed directly underneath Home & Away team codes)
        set_classes(1019, ["row-direction-always-normal", "flex-no-shrink-class", "fea-sb-kit-strip", "fea-sb-kit-strip--home"])
        set_classes(1034, ["flex-grow-class", "fea-sb-kit-half"])
        set_classes(1035, ["flex-grow-class", "fea-sb-kit-half"])
        set_classes(1059, ["flex-grow-class", "fea-sb-kit-swatch"])
        set_classes(1061, ["flex-grow-class", "fea-sb-kit-swatch"])

        set_classes(1021, ["row-direction-always-normal", "flex-no-shrink-class", "fea-sb-kit-strip", "fea-sb-kit-strip--away"])
        set_classes(1041, ["flex-grow-class", "fea-sb-kit-half"])
        set_classes(1042, ["flex-grow-class", "fea-sb-kit-half"])
        set_classes(1066, ["flex-grow-class", "fea-sb-kit-swatch"])
        set_classes(1068, ["flex-grow-class", "fea-sb-kit-swatch"])

        # Home & Away team wings (team code + red-card pips + live club crest)
        set_classes(1018, ["row-direction-always-normal", "fea-sb-team-wing", "fea-sb-team-wing--home"])
        set_classes(1032, ["fea-sb-team-inner", "fea-sb-team-inner--home"])
        set_classes(1083, ["sitext", "fea-sb-team-code", "fea-sb-team-code--home"])
        set_classes(1084, ["sitext", "fea-sb-team-code", "fea-sb-team-code--home"])
        set_classes(1057, ["row-direction-normal", "fea-sb-redcards", "fea-sb-redcards--home"])

        set_classes(1022, ["row-direction-always-normal", "fea-sb-team-wing", "fea-sb-team-wing--away"])
        set_classes(1044, ["fea-sb-team-inner", "fea-sb-team-inner--away"])
        set_classes(1091, ["sitext", "fea-sb-team-code", "fea-sb-team-code--away"])
        set_classes(1092, ["sitext", "fea-sb-team-code", "fea-sb-team-code--away"])
        set_classes(1071, ["row-direction-normal", "fea-sb-redcards", "fea-sb-redcards--away"])

        # Center score chamber (HomeScore | Separator | AwayScore)
        set_classes(1020, ["row-direction-always-normal", "fea-sb-score-pod"])
        set_classes(1037, ["sitext", "fea-sb-score-digit", "fea-sb-score-digit--home"])
        set_classes(1038, ["sitext", "fea-sb-score-sep"])
        set_classes(1039, ["sitext", "fea-sb-score-digit", "fea-sb-score-digit--away"])

        # Second-leg aggregate pill
        set_classes(1009, ["row-direction-always-normal", "fea-sb-agg-vis"])
        set_classes(1024, ["row-direction-always-normal", "fea-sb-agg-pod"])
        set_classes(1046, ["row-direction-always-normal", "fea-sb-agg-scores"])
        set_classes(1073, ["sitext", "fea-sb-agg-digit"])
        set_classes(1074, ["sitext", "fea-sb-agg-sep"])
        set_classes(1075, ["sitext", "fea-sb-agg-digit"])
        set_classes(1047, ["sitext", "fea-sb-agg-label"])

        # Register native TeamIcon24px template (GUID 3d16f4ed68aaefd46a59beaafd3e2066)
        usings = tt.setdefault("m_Usings", [])
        if not any(u.get("alias") == "TeamIcon24px" for u in usings):
            usings.append({
                "alias": "TeamIcon24px",
                "path": "3d16f4ed68aaefd46a59beaafd3e2066",
                "asset": {"m_FileID": 0, "m_PathID": 0},
            })

        next_rid = max(r["rid"] for r in refs) + 20
        existing_ids: set[int] = set()
        for r in refs:
            for k, v in (r.get("data") or {}).items():
                if k in ("m_Id", "uxmlAssetId", "m_ParentId") and isinstance(v, int):
                    existing_ids.add(v)
        next_elem_id = id_base

        def new_rid() -> int:
            nonlocal next_rid
            v = next_rid
            next_rid += 1
            return v

        def new_elem_id() -> int:
            nonlocal next_elem_id
            while next_elem_id in existing_ids:
                next_elem_id += 1
            v = next_elem_id
            existing_ids.add(v)
            next_elem_id += 1
            return v

        proto_remap = copy.deepcopy(by_rid[1019])
        proto_remap_sd = copy.deepcopy(by_rid[1036])
        proto_tpl = copy.deepcopy(by_rid[1013])
        proto_tpl_sd = copy.deepcopy(by_rid[1026])

        def spawn_team_crest(parent_rid: int, side: str, team_path: str, oppo_path: str) -> int:
            rm_rid = new_rid()
            rm_sd_rid = new_rid()
            rm_uid = new_elem_id()
            tp_rid = new_rid()
            tp_sd_rid = new_rid()
            tp_uid = new_elem_id()

            rm_el = copy.deepcopy(proto_remap)
            rm_el["rid"] = rm_rid
            rm_el["data"]["m_Id"] = rm_uid
            rm_el["data"]["m_Parent"] = {"rid": parent_rid}
            rm_el["data"]["m_Children"] = [{"rid": tp_rid}]
            rm_el["data"]["m_RuleIndex"] = -1
            rm_el["data"]["m_Classes"] = ["flex-no-shrink-class", "fea-sb-crest-slot", f"fea-sb-crest-slot--{side}"]
            rm_el["data"]["m_SerializedData"] = {"rid": rm_sd_rid}

            rm_sd = copy.deepcopy(proto_remap_sd)
            rm_sd["rid"] = rm_sd_rid
            rm_sd["data"]["uxmlAssetId"] = rm_uid
            rm_sd["data"]["name"] = f"fea-sb-crest-{side}"
            rm_sd["data"]["name_UxmlAttributeFlags"] = 1
            rm_sd["data"]["Mappings"] = [
                {"m_serialisedType": 0, "from": "team", "to": {"m_path": team_path}, "type": {"id": 1145176088}},
                {"m_serialisedType": 0, "from": "oppoteam", "to": {"m_path": oppo_path}, "type": {"id": 1145176088}},
            ]
            rm_sd["data"]["Mappings_UxmlAttributeFlags"] = 1

            tp_el = copy.deepcopy(proto_tpl)
            tp_el["rid"] = tp_rid
            tp_el["data"]["m_Id"] = tp_uid
            tp_el["data"]["m_Parent"] = {"rid": rm_rid}
            tp_el["data"]["m_Children"] = []
            tp_el["data"]["m_RuleIndex"] = -1
            tp_el["data"]["m_Classes"] = ["fea-sb-crest-img"]
            tp_el["data"]["m_TemplateAlias"] = "TeamIcon24px"
            tp_el["data"]["m_SerializedData"] = {"rid": tp_sd_rid}

            tp_sd = copy.deepcopy(proto_tpl_sd)
            tp_sd["rid"] = tp_sd_rid
            tp_sd["data"]["uxmlAssetId"] = tp_uid
            tp_sd["data"]["name"] = f"fea-sb-crest-tpl-{side}"
            tp_sd["data"]["name_UxmlAttributeFlags"] = 1
            tp_sd["data"]["templateId"] = "TeamIcon24px"
            tp_sd["data"]["templateId_UxmlAttributeFlags"] = 1

            refs.extend([rm_el, rm_sd, tp_el, tp_sd])
            by_rid[rm_rid] = rm_el
            by_rid[rm_sd_rid] = rm_sd
            by_rid[tp_rid] = tp_el
            by_rid[tp_sd_rid] = tp_sd
            return rm_rid

        home_crest_rid = spawn_team_crest(1018, "home", "match.HomeTeam", "match.AwayTeam")
        away_crest_rid = spawn_team_crest(1022, "away", "match.AwayTeam", "match.HomeTeam")

        # Reparent horizontal 2-color kit underline bars inside Home & Away team text containers
        by_rid[1019]["data"]["m_Parent"] = {"rid": 1032}
        by_rid[1032]["data"]["m_Children"] = [{"rid": 1056}, {"rid": 1057}, {"rid": 1019}]

        by_rid[1021]["data"]["m_Parent"] = {"rid": 1044}
        by_rid[1044]["data"]["m_Children"] = [{"rid": 1070}, {"rid": 1071}, {"rid": 1021}]

        # Home wing: [Crest, TeamCode+RedCards+KitUnderline]; Away wing: [TeamCode+RedCards+KitUnderline, Crest]
        by_rid[1018]["data"]["m_Children"] = [{"rid": home_crest_rid}, {"rid": 1032}]
        by_rid[1022]["data"]["m_Children"] = [{"rid": 1044}, {"rid": away_crest_rid}]

        # Main angled matchup pod: [HomeWing, ScoreChamber, AwayWing]
        by_rid[1008]["data"]["m_Children"] = [
            {"rid": 1018},
            {"rid": 1020},
            {"rid": 1022},
        ]
        refs.sort(key=lambda r: r["rid"])

    patch_match_scoreboard(sb_tree)
    validate_vta_refids(sb_tree, "Scoreboard(pre-save)")
    sb_obj.save_typetree(sb_tree)

    PID_MATCH_OVERVIEW_HEADER = -7819803725380563227
    oh_obj = next(
        (o for o in env_match.objects if o.type.name == "MonoBehaviour" and o.path_id == PID_MATCH_OVERVIEW_HEADER),
        None,
    )
    assert oh_obj is not None, f"Missing OverviewHeader ({PID_MATCH_OVERVIEW_HEADER}) in match bundle"
    oh_orig_raw = bytes(oh_obj.get_raw_data())
    oh_tree = oh_obj.read_typetree()
    assert oh_tree["m_Name"] == "OverviewHeader"

    def patch_match_overview_header(tt: dict, id_base: int = 710297000) -> None:
        refs = tt["references"]["RefIds"]
        by_rid = {r["rid"]: r for r in refs}
        next_rid = max(r["rid"] for r in refs) + 20
        existing_ids: set[int] = set()
        for r in refs:
            for k, v in (r.get("data") or {}).items():
                if k in ("m_Id", "uxmlAssetId", "m_ParentId") and isinstance(v, int):
                    existing_ids.add(v)
        next_elem_id = id_base

        def new_rid() -> int:
            nonlocal next_rid
            v = next_rid
            next_rid += 1
            return v

        def new_elem_id() -> int:
            nonlocal next_elem_id
            while next_elem_id in existing_ids:
                next_elem_id += 1
            v = next_elem_id
            existing_ids.add(v)
            next_elem_id += 1
            return v

        vis_rid, vis_sd_rid, vis_uid = new_rid(), new_rid(), new_elem_id()
        bug_rid, bug_sd_rid, bug_uid = new_rid(), new_rid(), new_elem_id()

        vis_el = copy.deepcopy(by_rid[1040])
        vis_el["rid"] = vis_rid
        vis_el["data"]["m_Id"] = vis_uid
        vis_el["data"]["m_Parent"] = {"rid": 1020}
        vis_el["data"]["m_Children"] = [{"rid": bug_rid}]
        vis_el["data"]["m_RuleIndex"] = -1
        vis_el["data"]["m_Classes"] = ["fea-tv-channel-vis"]
        vis_el["data"]["m_SerializedData"] = {"rid": vis_sd_rid}

        vis_sd = copy.deepcopy(by_rid[1054])
        vis_sd["rid"] = vis_sd_rid
        vis_sd["data"]["uxmlAssetId"] = vis_uid
        vis_sd["data"]["name"] = "fea-tv-channel-vis"
        vis_sd["data"]["name_UxmlAttributeFlags"] = 1
        vis_sd["data"]["pickingMode"] = 1
        vis_sd["data"]["pickingMode_UxmlAttributeFlags"] = 1
        vis_sd["data"]["InvertDirectBinding"] = 1
        vis_sd["data"]["InvertDirectBinding_UxmlAttributeFlags"] = 1
        vis_sd["data"]["Binding"] = {
            "m_kind": 1,
            "m_direct": {"Path": {"m_path": "match.IsInOverview"}, "Nullable": 0},
            "m_visualFunction": {
                "m_target": {"m_guid": ""},
                "m_inputs": {"m_variable": {"m_argumentBytes": []}},
                "m_outputs": {"m_variable": {"m_argumentBytes": []}},
            },
        }
        vis_sd["data"]["Binding_UxmlAttributeFlags"] = 1

        bug_el = copy.deepcopy(by_rid[1035])
        bug_el["rid"] = bug_rid
        bug_el["data"]["m_Id"] = bug_uid
        bug_el["data"]["m_Parent"] = {"rid": vis_rid}
        bug_el["data"]["m_Children"] = []
        bug_el["data"]["m_RuleIndex"] = -1
        bug_el["data"]["m_Classes"] = ["fea-tv-channel-bug"]
        bug_el["data"]["m_SerializedData"] = {"rid": bug_sd_rid}

        bug_sd = copy.deepcopy(by_rid[1047])
        bug_sd["rid"] = bug_sd_rid
        bug_sd["data"]["uxmlAssetId"] = bug_uid
        bug_sd["data"]["name"] = "fea-tv-channel-bug"
        bug_sd["data"]["name_UxmlAttributeFlags"] = 1
        bug_sd["data"]["pickingMode"] = 1
        bug_sd["data"]["pickingMode_UxmlAttributeFlags"] = 1

        refs.extend([vis_el, vis_sd, bug_el, bug_sd])
        by_rid[1020]["data"]["m_Children"] = [{"rid": 1027}, {"rid": vis_rid}, {"rid": 1028}]
        refs.sort(key=lambda r: r["rid"])

    patch_match_overview_header(oh_tree)
    validate_vta_refids(oh_tree, "OverviewHeader(pre-save)")
    oh_obj.save_typetree(oh_tree)

    patched_match_bytes = env_match.file.save(packer="lz4")
    verify_match = UnityPy.load(patched_match_bytes)
    found_goal = next(
        (o for o in verify_match.objects if o.type.name == "MonoBehaviour" and o.path_id == PID_GOAL_SCORED_POPUP),
        None,
    )
    assert found_goal is not None, "Reload missing GoalScoredPopup"
    vt_goal = found_goal.read_typetree()
    assert vt_goal["m_Name"] == "GoalScoredPopup"
    validate_vta_refids(vt_goal, "GoalScoredPopup(post-save)")
    patched_goal_raw = bytes(found_goal.get_raw_data())
    assert patched_goal_raw != m_orig_raw, "GoalScoredPopup did not change"
    goal_ops = make_delta(m_orig_raw, patched_goal_raw)
    assert apply_delta(m_orig_raw, goal_ops) == patched_goal_raw, "Delta verification failed for GoalScoredPopup"
    goal_ins = sum(len(base64.b64decode(o["data"])) for o in goal_ops if o["op"] == "insert")
    total_inserted += goal_ins
    goal_orig_sha = hashlib.sha256(m_orig_raw).hexdigest()
    goal_patched_sha = hashlib.sha256(patched_goal_raw).hexdigest()
    print(
        f"[OK] GoalScoredPopup: {len(m_orig_raw)} -> {len(patched_goal_raw)} bytes "
        f"(+{goal_ins} inserted bytes, {len(goal_ops)} ops)"
    )

    found_sb = next(
        (o for o in verify_match.objects if o.type.name == "MonoBehaviour" and o.path_id == PID_MATCH_SCOREBOARD),
        None,
    )
    assert found_sb is not None, "Reload missing Scoreboard"
    vt_sb = found_sb.read_typetree()
    assert vt_sb["m_Name"] == "Scoreboard"
    validate_vta_refids(vt_sb, "Scoreboard(post-save)")
    patched_sb_raw = bytes(found_sb.get_raw_data())
    assert patched_sb_raw != sb_orig_raw, "Scoreboard did not change"
    sb_ops = make_delta(sb_orig_raw, patched_sb_raw)
    assert apply_delta(sb_orig_raw, sb_ops) == patched_sb_raw, "Delta verification failed for Scoreboard"
    sb_ins = sum(len(base64.b64decode(o["data"])) for o in sb_ops if o["op"] == "insert")
    total_inserted += sb_ins
    sb_orig_sha = hashlib.sha256(sb_orig_raw).hexdigest()
    sb_patched_sha = hashlib.sha256(patched_sb_raw).hexdigest()
    print(
        f"[OK] Scoreboard: {len(sb_orig_raw)} -> {len(patched_sb_raw)} bytes "
        f"(+{sb_ins} inserted bytes, {len(sb_ops)} ops)"
    )

    found_oh = next(
        (o for o in verify_match.objects if o.type.name == "MonoBehaviour" and o.path_id == PID_MATCH_OVERVIEW_HEADER),
        None,
    )
    assert found_oh is not None, "Reload missing OverviewHeader"
    vt_oh = found_oh.read_typetree()
    assert vt_oh["m_Name"] == "OverviewHeader"
    validate_vta_refids(vt_oh, "OverviewHeader(post-save)")
    patched_oh_raw = bytes(found_oh.get_raw_data())
    assert patched_oh_raw != oh_orig_raw, "OverviewHeader did not change"
    oh_ops = make_delta(oh_orig_raw, patched_oh_raw)
    assert apply_delta(oh_orig_raw, oh_ops) == patched_oh_raw, "Delta verification failed for OverviewHeader"
    oh_ins = sum(len(base64.b64decode(o["data"])) for o in oh_ops if o["op"] == "insert")
    total_inserted += oh_ins
    oh_orig_sha = hashlib.sha256(oh_orig_raw).hexdigest()
    oh_patched_sha = hashlib.sha256(patched_oh_raw).hexdigest()
    print(
        f"[OK] OverviewHeader: {len(oh_orig_raw)} -> {len(patched_oh_raw)} bytes "
        f"(+{oh_ins} inserted bytes, {len(oh_ops)} ops)"
    )

    match_patches = [
        {
            "assetName": "GoalScoredPopup",
            "pathId": PID_GOAL_SCORED_POPUP,
            "originalSha256": goal_orig_sha,
            "patchedSha256": goal_patched_sha,
            "originalSize": len(m_orig_raw),
            "patchedSize": len(patched_goal_raw),
            "ops": goal_ops,
        },
        {
            "assetName": "Scoreboard",
            "pathId": PID_MATCH_SCOREBOARD,
            "originalSha256": sb_orig_sha,
            "patchedSha256": sb_patched_sha,
            "originalSize": len(sb_orig_raw),
            "patchedSize": len(patched_sb_raw),
            "ops": sb_ops,
        },
        {
            "assetName": "OverviewHeader",
            "pathId": PID_MATCH_OVERVIEW_HEADER,
            "originalSha256": oh_orig_sha,
            "patchedSha256": oh_patched_sha,
            "originalSize": len(oh_orig_raw),
            "patchedSize": len(patched_oh_raw),
            "ops": oh_ops,
        },
    ]

    DELTA_OUT.parent.mkdir(parents=True, exist_ok=True)
    all_bundles = [
        {
            "bundle": BUNDLE_NAME,
            "patches": gameworld_patches,
        },
        {
            "bundle": TILES_BUNDLE_NAME,
            "patches": tiles_patches,
        },
        {
            "bundle": GLOBAL_BUNDLE_NAME,
            "patches": global_patches,
        },
        {
            "bundle": MATCH_BUNDLE_NAME,
            "patches": match_patches,
        },
    ]
    bundles = []
    for entry in all_bundles:
        allowed = ALLOWED_ASSETS.get(entry["bundle"], set())
        kept = [p for p in entry["patches"] if p["assetName"] in allowed]
        if kept:
            bundles.append({"bundle": entry["bundle"], "patches": kept})
    payload = {
        "schema": 3,
        "format": "fea-vta-delta-v3",
        "bundles": bundles,
    }
    DELTA_OUT.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(
        f"[OK] Wrote Schema-3 multi-bundle clean-room delta: {DELTA_OUT} "
        f"({DELTA_OUT.stat().st_size:,} bytes, {total_inserted:,} total inserted bytes, 0 SI assets)"
    )


if __name__ == "__main__":
    main()