import { useCallback, useEffect, useRef, useState } from "react";
import { api, toEngineError } from "./api";
import type { DownloadProgress, DownloadResult, ReleaseCheck } from "./types";

export interface UpdateState {
  check: ReleaseCheck | null;
  checking: boolean;
  dismissed: boolean;
  downloading: boolean;
  progress: DownloadProgress | null;
  result: DownloadResult | null;
  error: string | null;
  recheck: () => Promise<void>;
  dismiss: () => void;
  download: () => Promise<void>;
  openReleasePage: (url: string) => void;
}

/// Version check plus on-demand download state shared by the startup banner
/// and the Settings / About card. Nothing installs automatically.
export function useUpdate(): UpdateState {
  const [check, setCheck] = useState<ReleaseCheck | null>(null);
  const [checking, setChecking] = useState(false);
  const [dismissed, setDismissed] = useState(false);
  const [downloading, setDownloading] = useState(false);
  const [progress, setProgress] = useState<DownloadProgress | null>(null);
  const [result, setResult] = useState<DownloadResult | null>(null);
  const [error, setError] = useState<string | null>(null);
  const busy = useRef(false);

  const recheck = useCallback(async () => {
    setChecking(true);
    try {
      const client = await api();
      const next = await client.checkLatestRelease();
      setCheck(next);
    } catch (failure) {
      setCheck({
        currentVersion: "",
        latestVersion: null,
        status: "networkError",
        message: toEngineError(failure).message,
        release: null,
      });
    } finally {
      setChecking(false);
    }
  }, []);

  useEffect(() => {
    void recheck();
  }, [recheck]);

  useEffect(() => {
    let stop: (() => void) | null = null;
    let cancelled = false;
    void (async () => {
      try {
        const client = await api();
        const off = await client.onDownloadProgress((event) => setProgress(event));
        if (cancelled) off();
        else stop = off;
      } catch {
        // The progress listener is optional; the download still reports its result.
      }
    })();
    return () => {
      cancelled = true;
      stop?.();
    };
  }, []);

  const release = check?.release ?? null;

  const download = useCallback(async () => {
    if (!release || busy.current) return;
    busy.current = true;
    setDownloading(true);
    setError(null);
    setResult(null);
    setProgress(null);
    try {
      const client = await api();
      const done = await client.downloadReleaseAsset(
        release.assetName,
        release.downloadUrl,
        release.sha256sumsUrl,
      );
      setResult(done);
    } catch (failure) {
      setError(toEngineError(failure).message);
    } finally {
      busy.current = false;
      setDownloading(false);
    }
  }, [release]);

  const openReleasePage = useCallback((url: string) => {
    void api()
      .then((client) => client.openLink(url))
      .catch(() => {
        // Opening the browser is best-effort.
      });
  }, []);

  return {
    check,
    checking,
    dismissed,
    downloading,
    progress,
    result,
    error,
    recheck,
    dismiss: () => setDismissed(true),
    download,
    openReleasePage,
  };
}
