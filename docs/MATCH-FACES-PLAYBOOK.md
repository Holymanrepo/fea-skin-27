# Maç Yüzleri Playbook'u (v0.2.9)

Bu belge, canlı oyunda %100 doğrulanmış maç yüzleri mimarisini ve güvenli
bundle yama protokolünü kaydeder. Yeni bir hedef eklemeden önce buradaki
doğrulanmış listeye bakın.

## 1. Toplam Yama Kapsamı

**14 VTA / 2 Bundle (oyunda görsel olarak doğrulandı, PASS)**

| Bundle | VTA |
|---|---:|
| `ui-visualtreeassets_assets_gameworldvisualtreeassetpreload.bundle` | 11 |
| `ui-visualtreeassets_assets_globalvisualtreeassetpreload.bundle` | 3 |

## 2. Canlı Maç Alt Kadro + Yedek Şeridi (`Kadro`)

- Ana şerit kapsayıcısı `matchvisualtreeassetpreload` içindeki `SquadOverview`
  (`4934403862489788947`) olsa da satır kartları (`PlayersList`,
  `SubsPlayersList`, `PlayersListSmall`, `SubsPlayersListSmall`) `gameworld`
  içindeki **`SquadOverviewPlayerBlock` (`8153607655464179241`)** ve
  **`SquadOverviewPlayerBlockSmall` (`8221223922909989977`)** VTA'larıdır.
- **Kesin veri bağlaması:** `person` → `playerinfo.person`.
- **Çalışan USS kuralları** (`modules/tactics-faces.uss` ve
  `modules/match-faces.uss`): `fea-subs-face-slot`, `fea-match-face`,
  `#PersonPicture`, `#PersonImage`.
- **Forma gizleme:** `#SubsShirt` ve
  `.base-template-grow.margin-global-gap-extra-small FMTacticsShirt`.
- **Üst sınıf kısıtlaması KONULMAZ** (`.fea-match-strip` benzeri bir ata
  sınıfına bağlanmaz).

## 3. Takım Konuşması / Kenar Sesleniş Hücreleri (v0.2.7)

| VTA | path_id | Person bağlama yolu |
|---|---|---|
| `PlayerKitNameCell` | `6142720967692813199` | `matchplayer.Person` |
| `PlayerKitShoutNameCell` | `6518712978760578357` | `matchplayer.Person` |

- `PersonPicture` şablonu `MatchDugoutEvent_PreMatchAdvice`
  (`-8481717631244027132`) donorundaki 8 kayıtlık `PersonIcon` kapanışından
  klonlanır; `m_Usings` GUID `a3126e03e5bea6348ba86f23b5c5d7de`.
- Yeni kök `ComponentElement` `[1004].m_Children` başına eklenir; hiçbir vanilla
  düğüm silinmez. `PlayerKitNameCell` `[1013] FMTacticsShirt` düğümü
  `fea-kit-hidden`, `PlayerKitShoutNameCell` `[1006] BindableSwitchElement`
  (`KitSwitch`) düğümü `fea-shout-kit-hidden` sınıfıyla USS üzerinden gizlenir.
- USS: `.fea-kit-hidden, .fea-shout-kit-hidden` ve `.fea-kit-face-slot`.

## 4. Saha Diziliş ve Yedek Şablonları (Çalışan Diğer Hedefler)

| VTA | path_id | Person bağlama yolu |
|---|---|---|
| `FormationPositionFilled` | `5057499412891393253` | `Position.MatchPlayer.Person` |
| `MatchTacticsPositionFilledMedium` | `5602875201237359596` | `Position.MatchPlayer.Person` |
| `TacticsMatchPositionFilled` | `2040735658139592085` | `Position.matchplayer.person` |
| `TacticsPastMatchPositionFilled` | `919276422481836312` | `Position.player` |
| `TeamFormationSubsRow` | `2584811033485076174` | `row.person` |

### 4.1 Takım Haberleri — Tahmini Diziliş Mini Sahası (v0.2.8)

- `TeamNewsPanel_PredictedFormation` (`-5408116614922165696`) → `PitchTile_4x4`
  → `MatchTacticsPositionFilledMedium` (`5602875201237359596`).
- Kök `BindingRootComponent` `position` tipi `TacticsPositionMatchInformation`
  (`944924722`) olduğunda yüzün altına `fea-tile-face-capsule` eklenir:
  - `fea-tile-surname`: `TextBinding` kind 1 direct `person.ShirtName`,
    `DebugDisplay="[Surname]"`.
  - `fea-tile-role`: `FormationPositionFilled` `[1044]` rol `SIText` klonu
    (GUID `f97abdf5a74842647ba921d183f4a3eb`, 206 bayt `m_argumentBytes`);
    `roledata` ValueProperty (`position.PositionRole` + `position.IsInPossession`)
    Formation `[1003]`'ten eklenir.
- Yeni düğümlerde `m_RuleIndex=-1`, `pickingMode=1`; hiçbir vanilla düğüm
  silinmez, diğer 13 VTA değiştirilmez.
- v0.2.9: Kapsül `[1064]` sabit 24x24 kit kutusu `[1012]` içinde kırpılmasın
  diye `[1007].m_Children = [1012, 1064]` olarak bir üst seviyeye taşınır
  (`m_Parent` rid `1007`); `[1012].m_Children` yalnızca `[1014]` kalır.
  Final USS: `.fea-formation-face-slot-tile` 26px; `.fea-tile-face-capsule`
  `flex-direction: column; align-items: center; justify-content: center;
  margin-top: 1px; padding: 1px 4px; max-width: 78px; min-height: 0;
  border-radius: 6px; background-color: rgba(8, 10, 14, 0.86);
  align-self: center; flex-shrink: 0; overflow: hidden;`;
  `.fea-tile-role` `font-size: 7px; -unity-font-style: bold; color: #f5c542;
  margin-right: 0; margin-bottom: -1px; white-space: nowrap;`;
  `.fea-tile-surname` `font-size: 8px; color: #ffffff; white-space: nowrap;
  overflow: hidden; text-overflow: ellipsis; max-width: 72px;`.

## 7. Doğrulanmış Yeni VTA'lar (v0.2.7/v0.2.9)

- **`PlayerKitNameCell` (`6142720967692813199`):** `[1013] FMTacticsShirt → fea-kit-hidden`;
  `[1004].m_Children[0]` konumuna 8 kayıtlık `PersonPicture` kapanışı
  (`fea-match-face`, `fea-kit-face-slot`, 32×32px), `person → matchplayer.Person`
  (`type.id=1145176065`).
- **`PlayerKitShoutNameCell` (`6518712978760578357`):** İçinde `FMTacticsShirt`
  düğümü yoktur; 2D forma `[1006] BindableSwitchElement (KitSwitch)` ile
  çizilir (`fea-shout-kit-hidden`), `[1004].m_Children[0]` konumuna aynı 8
  kayıtlık `PersonPicture` kapanışı eklenir. Global `FMTacticsShirt`
  gizlemesi yapılmaz.
- **`MatchTacticsPositionFilledMedium` (`5602875201237359596`):** Takım
  Haberleri → Tahmini Diziliş mini sahası bu VTA'yı kullanır
  (`TeamNewsPanel_PredictedFormation` → `PitchTile_4x4` →
  `PositionTemplateAsset GUID 7f82d698022c2b7469658ef40eb7d580`).

## 8. Mini Saha Kapsül Kuralı (`MatchTacticsPositionFilledMedium`)

- Root `position` tipi `944924722` (`TacticsPositionMatchInformation`)
  kanıtlıdır; `roledata` (`position.PositionRole` + `position.IsInPossession`),
  206 bayt rol `SIText` (`f97abdf5a74842647ba921d183f4a3eb`) ve
  `person.ShirtName` güvenli çalışır.
- `[1064]` (`fea-tile-face-capsule`) kesinlikle sabit 24×24px `[1012]`
  kutusunun içine değil, bir üstteki `[1007]` düğümüne
  (`[1007].m_Children = [1012, 1064]`, `m_Parent.rid = 1007`) bağlanmalıdır;
  aksi halde kırpılıp görünmez kalır.
- Doğrulanan final USS: yukarıdaki (4.1) final USS değerleri.

## 5. Kara Liste — Tekrar Denenmeyecek Yanlış Hedefler

- `TacticalPlannerSubsBlock` (taktik ekranı içindir, canlı maç alt şeridini
  etkilemez).
- `PlayerCellInMatch` (`-498859349613660051`) ve `PlayerMatchKit`
  (`1807927954121542955`).

## 6. Zorunlu Güvenli Yama Sırası (Çift Yama Önleme)

1. FM27 kapalı olmalı.
2. `RESTORE.ps1 -IncludeBundles -Apply -Force` ile vanilla duruma dön.
3. `build_fea_ui_patch.py` **ASLA** yamalı oyun klasöründen değil, yalnızca
   temiz vanilla bundle'lardan çalıştırılır.
4. `Build-Skin.ps1` → `Patch-Bundles.ps1` → `Deploy.ps1`.
5. Tüm metin dosyalarında sıfır eski marka/önek izi doğrulanır.
