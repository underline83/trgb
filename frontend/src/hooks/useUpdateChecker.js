// useUpdateChecker — polling /version.json ogni N minuti
// Se la versione sul server è diversa da quella in memoria,
// segnala che c'è un aggiornamento disponibile.

import { useState, useEffect, useCallback, useRef } from "react";
import { BUILD_VERSION } from "../build_version";

const POLL_INTERVAL = 5 * 60 * 1000; // 5 minuti

export default function useUpdateChecker() {
  const [updateAvailable, setUpdateAvailable] = useState(false);
  const baseline = useRef(null);

  const check = useCallback(async () => {
    try {
      const res = await fetch("/version.json?_=" + Date.now(), {
        cache: "no-store",
      });
      if (!res.ok) return;
      const data = await res.json();
      if (!data.version) return;
      if (data.live) {
        // Dev server in produzione (2026-12-01): la versione cambia a ogni push
        // che tocca il frontend. Si confronta con quella vista all'apertura.
        if (baseline.current === null) baseline.current = data.version;
        else if (data.version !== baseline.current) setUpdateAvailable(true);
      } else if (data.version !== BUILD_VERSION) {
        setUpdateAvailable(true);
      }
    } catch {
      // offline o errore — ignora silenziosamente
    }
  }, []);

  useEffect(() => {
    // Subito: fissa la versione di partenza (serve al confronto «live»).
    check();
    // Poi dopo 30 secondi e a intervalli.
    const initial = setTimeout(check, 30_000);
    const interval = setInterval(check, POLL_INTERVAL);
    return () => {
      clearTimeout(initial);
      clearInterval(interval);
    };
  }, [check]);

  const reload = useCallback(() => {
    window.location.reload();
  }, []);

  return { updateAvailable, reload };
}
