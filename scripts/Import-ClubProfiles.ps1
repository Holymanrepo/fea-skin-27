[CmdletBinding()]
param(
    [Parameter(Mandatory = $true, Position = 0)]
    [string]$InputPath,

    [string]$CatalogPath = 'D:\Fea Skin\src\config\club-profiles.json',

    [string]$ProjectRoot = 'D:\Fea Skin',

    [switch]$DryRun,

    [switch]$Apply
)

$ErrorActionPreference = 'Stop'

# --- Helpers ---------------------------------------------------------------
function Convert-HexToRgb { param([string]$Hex); $h = $Hex.TrimStart('#'); return @([Convert]::ToInt32($h.Substring(0,2),16),[Convert]::ToInt32($h.Substring(2,2),16),[Convert]::ToInt32($h.Substring(4,2),16)) }
function Format-Rgba { param([string]$Hex,[double]$Alpha); $rgb = Convert-HexToRgb $Hex; $a = $Alpha.ToString([System.Globalization.CultureInfo]::InvariantCulture); return ("rgba({0}, {1}, {2}, {3})" -f $rgb[0],$rgb[1],$rgb[2],$a) }

$requiredColors = @('bgDark','bg','surfaceDark','surface','surfaceRaised','surfaceLight','surfaceHover','primary','secondary','onPrimary')

function Read-InputFile {
    param([string]$Path)
    $ext = [System.IO.Path]::GetExtension($Path).ToLowerInvariant()
    if ($ext -eq '.json') {
        $raw = Get-Content -LiteralPath $Path -Raw -Encoding UTF8
        $obj = $raw | ConvertFrom-Json
        if ($obj -is [Array]) { return $obj }
        if ($obj.profiles) { return $obj.profiles }
        throw "JSON formati taninmiyor: 'profiles' dizisi veya dogrudan dizi bekleniyor."
    }
    elseif ($ext -eq '.csv') {
        $rows = Import-Csv -LiteralPath $Path -Encoding UTF8
        $out = New-Object System.Collections.Generic.List[object]
        foreach ($row in $rows) {
            $aliases = @()
            if ($row.aliases) { $aliases = @($row.aliases -split ';' | ForEach-Object { $_.Trim() } | Where-Object { $_ }) }
            $palette = @{}
            foreach ($k in $requiredColors) {
                $palette[$k] = [string]$row.$k
            }
            $profile = [ordered]@{
                slug = [string]$row.slug
                name = [string]$row.name
                category = if ($row.category) { [string]$row.category } else { 'club' }
                clubId = if ($row.clubId -and $row.clubId -ne '') { [int]$row.clubId } else { $null }
                stadiumId = if ($row.stadiumId -and $row.stadiumId -ne '') { [int]$row.stadiumId } else { $null }
                league = if ($row.league) { [string]$row.league } else { $null }
                aliases = $aliases
                palette = $palette
                heroAsset = if ($row.heroAsset) { [string]$row.heroAsset } else { "assets/clubs/$($row.slug).jpg" }
            }
            $out.Add($profile)
        }
        return ,@($out.ToArray())
    }
    else {
        throw "Desteklenmeyen dosya uzantisi: $ext (yalnizca .json veya .csv)"
    }
}

# --- Validate --------------------------------------------------------------
function Test-Profile {
    param([object]$Profile, [hashtable]$ExistingSlugs, [hashtable]$ExistingClubIds)
    $errors = New-Object System.Collections.Generic.List[string]
    $warnings = New-Object System.Collections.Generic.List[string]

    if (-not $Profile.slug -or $Profile.slug -eq '') { $errors.Add('slug bos') }
    if (-not $Profile.name -or $Profile.name -eq '') { $errors.Add('name bos') }
    if ($Profile.slug -and $ExistingSlugs.ContainsKey($Profile.slug)) { $errors.Add("slug cakismasi: $($Profile.slug)") }
    if ($Profile.clubId -and $ExistingClubIds.ContainsKey([string]$Profile.clubId)) { $errors.Add("clubId cakismasi: $($Profile.clubId)") }
    if ($Profile.heroAsset -and -not ($Profile.heroAsset -match '^assets/clubs/.+\.(jpg|png|webp)$')) { $errors.Add("heroAsset formati gecersiz: $($Profile.heroAsset)") }

    $pal = $Profile.palette
    if (-not $pal) { $errors.Add('palette bos') }
    else {
        foreach ($key in $requiredColors) {
            $val = $pal.$key
            if (-not $val -or $val -notmatch '^#[0-9a-fA-F]{6}$') {
                $errors.Add("palette.$key gecersiz: '$val'")
            }
        }
    }
    if ($Profile.heroAsset) {
        $heroPath = Join-Path $ProjectRoot ("src\styles\" + $Profile.heroAsset.Replace('/', '\'))
        if (-not (Test-Path -LiteralPath $heroPath)) {
            $warnings.Add("heroAsset dosyasi bulunamadi: $($Profile.heroAsset)")
        }
    }

    return [pscustomobject]@{
        Profile  = $Profile
        Errors   = $errors.ToArray()
        Warnings = $warnings.ToArray()
        Valid    = ($errors.Count -eq 0)
    }
}

# --- Main -----------------------------------------------------------------
if (-not (Test-Path -LiteralPath $InputPath)) { throw "Input dosyasi bulunamadi: $InputPath" }
if (-not (Test-Path -LiteralPath $CatalogPath)) { throw "Katalog bulunamadi: $CatalogPath" }

$catalog = Get-Content -LiteralPath $CatalogPath -Raw -Encoding UTF8 | ConvertFrom-Json
$existingSlugs = @{}
$existingClubIds = @{}
foreach ($p in $catalog.profiles) {
    $existingSlugs[$p.slug] = $true
    if ($p.clubId) { $existingClubIds[[string]$p.clubId] = $true }
}

$incoming = Read-InputFile -Path $InputPath
Write-Host ("INPUT {0} kayit okundu." -f $incoming.Count)

$results = New-Object System.Collections.Generic.List[object]
$validCount = 0
$invalidCount = 0
$warnCount = 0
foreach ($prof in $incoming) {
    $r = Test-Profile -Profile $prof -ExistingSlugs $existingSlugs -ExistingClubIds $existingClubIds
    if ($r.Valid) { $validCount++ } else { $invalidCount++ }
    if ($r.Warnings.Count -gt 0) { $warnCount++ }
    $results.Add($r)
    # mark slug as taken within this batch (avoid intra-batch duplicates)
    if ($r.Valid -and $r.Profile.slug) { $existingSlugs[$r.Profile.slug] = $true }
    if ($r.Valid -and $r.Profile.clubId) { $existingClubIds[[string]$r.Profile.clubId] = $true }
}

Write-Host ''
Write-Host 'Dogrulama sonucu:'
Write-Host ("  Gecerli: {0}  Gecersiz: {1}  Uyari: {2}" -f $validCount, $invalidCount, $warnCount)
foreach ($r in $results) {
    $slug = $r.Profile.slug
    if (-not $r.Valid) {
        Write-Host ("  [HATA] {0}: {1}" -f $slug, ($r.Errors -join '; '))
    }
    elseif ($r.Warnings.Count -gt 0) {
        Write-Host ("  [UYARI] {0}: {1}" -f $slug, ($r.Warnings -join '; '))
    }
    else {
        Write-Host ("  [OK] {0}" -f $slug)
    }
}

if ($DryRun) {
    Write-Host ''
    Write-Host 'DRY-RUN - kataloga yazilmadi.'
    exit 0
}

if (-not $Apply) {
    Write-Host ''
    Write-Host 'Ne -DryRun ne -Apply verildi; varsayilan dry-run. Yazmak icin -Apply kullanin.'
    exit 0
}

# --- Apply -----------------------------------------------------------------
$validProfiles = @($results | Where-Object { $_.Valid } | ForEach-Object { $_.Profile })
if ($validProfiles.Count -eq 0) { throw 'Eklenecek gecerli profil yok.' }

# Backup
$backupDir = Join-Path $ProjectRoot 'backups'
if (-not (Test-Path -LiteralPath $backupDir)) { New-Item -ItemType Directory -Force -Path $backupDir | Out-Null }
$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$backupPath = Join-Path $backupDir ("club-profiles-" + $stamp + ".json")
Copy-Item -LiteralPath $CatalogPath -Destination $backupPath -Force
Write-Host ("BACKUP {0}" -f $backupPath)

# Merge
$catalog.profiles = @($catalog.profiles) + $validProfiles
$jsonOut = $catalog | ConvertTo-Json -Depth 6
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)
[System.IO.File]::WriteAllText($CatalogPath, $jsonOut, $utf8NoBom)
