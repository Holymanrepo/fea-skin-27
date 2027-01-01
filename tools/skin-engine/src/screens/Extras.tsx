import { Action, Badge, Button, Card, Notice, OpenButton, Row } from "../components/ui";
import { useI18n } from "../i18n";
import type { Snapshot, StadiumPackStatus } from "../lib/types";

interface ExtrasProps {
  snapshot: Snapshot | null;
  stadiumPack: StadiumPackStatus | null;
  onDownloadStadiumPack: () => void;
  onInspectCustomStadiums: () => void;
  onOpenFolder: (which: "stadiums" | "backups" | "skin") => void;
  onRepairToVanilla: () => void;
}

export function Extras({
  snapshot,
  stadiumPack,
  onDownloadStadiumPack,
  onInspectCustomStadiums,
  onOpenFolder,
  onRepairToVanilla,
}: ExtrasProps) {
  const { t } = useI18n();
  const pack = stadiumPack ?? snapshot?.stadiumPack ?? null;
  const busyGame = snapshot?.gameRunning ?? false;

  const isActive =
    !!snapshot &&
    snapshot.skinInstalled &&
    (snapshot.allRequiredBundlesPatched || snapshot.platform === "mac");
  const needsRepair =
    !!snapshot &&
    snapshot.skinInstalled &&
    snapshot.platform !== "mac" &&
    !snapshot.allRequiredBundlesPatched;

  const statusBadge = !snapshot
    ? null
    : snapshot.gameRunning
      ? { label: t.extras.statusBadgeGameRunning, cls: "bg-warning/20 text-warning" }
      : isActive
        ? { label: t.extras.statusBadgeInstalled, cls: "bg-positive/20 text-positive" }
        : needsRepair
          ? { label: t.extras.statusBadgeNeedsRepair, cls: "bg-warning/20 text-warning" }
          : { label: t.extras.statusBadgeVanilla, cls: "bg-fill text-text-soft" };

  const packBadge = !pack
    ? null
    : pack.kind === "ready"
      ? { label: t.extras.stadiumBadgeReady(pack.imageCount.toLocaleString()), cls: "bg-positive/20 text-positive" }
      : pack.kind === "customReady"
        ? { label: t.extras.stadiumBadgeCustom(pack.imageCount), cls: "bg-primary/20 text-primary" }
        : pack.kind === "nestedFolder"
          ? { label: t.extras.stadiumBadgeNested, cls: "bg-warning/20 text-warning" }
          : pack.kind === "missingConfig"
            ? { label: t.extras.stadiumBadgeMissingConfig, cls: "bg-warning/20 text-warning" }
            : { label: t.extras.stadiumBadgeNotInstalled, cls: "bg-fill text-text-faint" };

  const canRepair = !!snapshot && !busyGame && (snapshot.canRestore || !!snapshot.game);

  return (
    <div className="scroll-area min-h-0 flex-1 px-5 py-6 sm:px-8 md:px-10 md:py-8">
      <div className="mx-auto max-w-[880px] space-y-4">
        <div>
          <h1 className="title">{t.extras.title}</h1>
          <p className="mt-1 text-text-soft">{t.extras.subtitle}</p>
        </div>

        {/* 1. Simple End-User Status & Single One-Click Repair / Return to Vanilla Card */}
        <Card>
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="card-title">{t.extras.statusCardTitle}</h2>
            {statusBadge && <Badge className={statusBadge.cls}>{statusBadge.label}</Badge>}
          </div>
          <p className="mt-1.5 text-[13.5px] text-text-soft">
            {isActive ? t.extras.statusCardBodyInstalled : t.extras.statusCardBodyPending}
          </p>

          <Action
            title={t.extras.repairTitle}
            body={snapshot?.canRestore ? t.extras.repairBody : `${t.extras.repairBody} ${t.extras.repairNoBackupHint}`}
            button={
              <Button
                size="sm"
                variant="secondary"
                disabled={!canRepair || !snapshot?.canRestore}
                onClick={onRepairToVanilla}
              >
                {t.extras.repairButton}
              </Button>
            }
          />
        </Card>

        {/* 2. Separate ~1.65 GiB FEA-27 Stadium Graphics Pack Verification Card */}
        <Card>
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h2 className="card-title">{t.extras.stadiumCardTitle}</h2>
            {packBadge && <Badge className={packBadge.cls}>{packBadge.label}</Badge>}
          </div>
          <p className="mt-1.5 text-[13.5px] text-text-soft">{t.extras.stadiumCardBody}</p>

          {pack && (
            <Row
              title={t.extras.stadiumFolderRow}
              detail={
                pack.hasConfigXml
                  ? t.extras.stadiumConfigReady((pack.configBytes / (1024 * 1024)).toFixed(2))
                  : t.extras.stadiumConfigMissing
              }
              value={pack.path}
              actions={
                <>
                  {pack.exists && (
                    <OpenButton label={t.extras.stadiumOpenFolder} onClick={() => onOpenFolder("stadiums")} />
                  )}
                  <Button size="sm" variant="primary" onClick={onDownloadStadiumPack}>
                    Download & Extract
                  </Button>
                  <Button size="sm" onClick={onInspectCustomStadiums}>
                    {t.extras.stadiumVerifyButton}
                  </Button>
                </>
              }
            />
          )}

          {pack?.kind === "nestedFolder" && pack.nestedPath && (
            <Notice tone="warning" title={t.extras.stadiumNestedTitle} className="mt-3">
              {t.extras.stadiumNestedBody} <span className="selectable font-mono">{pack.nestedPath}</span>
            </Notice>
          )}
          {pack?.kind === "missingConfig" && (
            <Notice tone="warning" title={t.extras.stadiumMissingConfigTitle} className="mt-3">
              {t.extras.stadiumMissingConfigBody(pack.imageCount)}
            </Notice>
          )}
        </Card>
      </div>
    </div>
  );
}
