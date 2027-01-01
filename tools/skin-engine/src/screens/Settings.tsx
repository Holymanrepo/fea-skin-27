import { Action, Button, Card, OpenButton, Row } from "../components/ui";
import { UpdateSettingsCard } from "../components/UpdatePanel";
import { LOCALE_OPTIONS, useI18n } from "../i18n";
import type { FolderKind, Snapshot } from "../lib/types";
import type { UpdateState } from "../lib/update";

interface SettingsProps {
  snapshot: Snapshot | null;
  update: UpdateState;
  onChangeGame: () => void;
  onChangeUser: () => void;
  onOpenFolder: (which: FolderKind) => void;
  onRestore: () => void;
  onUninstall: () => void;
  onCreateShortcut: () => void;
}

export function Settings(props: SettingsProps) {
  const { locale, setLocale, t } = useI18n();
  const { snapshot } = props;
  const busyGame = snapshot?.gameRunning ?? false;

  return (
    <div className="scroll-area min-h-0 flex-1 px-5 py-6 sm:px-8 md:px-10 md:py-8">
      <div className="mx-auto max-w-[780px] space-y-4">
        <h1 className="title">{t.settings.title}</h1>

        <UpdateSettingsCard state={props.update} appVersion={props.snapshot?.appVersion} />

        <Card>
          <h2 className="card-title">{t.settings.foldersCard}</h2>
          <Row
            title={t.settings.gameFolder}
            detail={snapshot?.game ? `${t.stores[snapshot.game.store]} • ${snapshot.game.version ?? "FM27"}` : undefined}
            value={snapshot?.game?.root ?? t.common.notFound}
            actions={
              <>
                {snapshot?.game && <OpenButton label={t.settings.openGameFolder} onClick={() => props.onOpenFolder("game")} />}
                <Button size="sm" onClick={props.onChangeGame}>
                  {t.common.change}
                </Button>
              </>
            }
          />
          <Row
            title={t.settings.userFolder}
            value={snapshot?.userDir ?? t.common.notFound}
            actions={
              <>
                {snapshot?.userDir && <OpenButton label={t.settings.openUserFolder} onClick={() => props.onOpenFolder("user")} />}
                <Button size="sm" onClick={props.onChangeUser}>
                  {t.common.change}
                </Button>
              </>
            }
          />
        </Card>

        <Card>
          <h2 className="card-title">{t.settings.recoveryCard}</h2>
          <Row
            title={t.settings.backupFolder}
            value={snapshot?.backupDir ?? ""}
            actions={<OpenButton label={t.settings.openBackupFolder} onClick={() => props.onOpenFolder("backups")} />}
          />
          <Action
            title={t.settings.repairActionTitle}
            body={t.settings.repairActionBody}
            button={
              <Button size="sm" disabled={busyGame || !snapshot?.canRestore} onClick={props.onRestore}>
                {t.settings.repairActionButton}
              </Button>
            }
          />
          <Action
            title={t.settings.uninstallTitle}
            body={t.settings.uninstallBody}
            button={
              <Button
                size="sm"
                variant="danger"
                disabled={busyGame || (!snapshot?.skinInstalled && !snapshot?.canRestore)}
                onClick={props.onUninstall}
              >
                {t.settings.uninstallButton}
              </Button>
            }
          />
        </Card>

        <Card>
          <h2 className="card-title">{t.settings.appCard}</h2>
          <Action
            title={t.settings.languageTitle}
            body={t.settings.languageBody}
            button={
              <div className="flex flex-wrap gap-1.5">
                {LOCALE_OPTIONS.map((opt) => (
                  <Button
                    key={opt.id}
                    size="sm"
                    variant={locale === opt.id ? "primary" : "secondary"}
                    onClick={() => setLocale(opt.id)}
                  >
                    {opt.label}
                  </Button>
                ))}
              </div>
            }
          />
          <Action
            title={t.settings.shortcutTitle}
            body={snapshot?.shortcutExists ? t.settings.shortcutBodyExists : t.settings.shortcutBodyCreate}
            button={
              <Button size="sm" onClick={props.onCreateShortcut}>
                {snapshot?.shortcutExists ? t.settings.shortcutRecreate : t.settings.shortcutCreate}
              </Button>
            }
          />
          <Action
            title={t.settings.logsTitle}
            body={snapshot?.logDir ?? ""}
            button={
              <Button size="sm" onClick={() => props.onOpenFolder("logs")}>
                {t.settings.openLogsButton}
              </Button>
            }
          />
        </Card>
      </div>
    </div>
  );
}
