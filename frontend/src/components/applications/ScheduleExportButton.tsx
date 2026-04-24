"use client";

import { useState } from "react";
import { messageFromBackendBody, parseBackendErrorBody } from "@/lib/backend-http";

type Props = {
  /** When set, export is limited to announced clubs in that season. */
  seasonId?: string;
};

function errorCode(body: unknown): string | null {
  if (typeof body !== "object" || body === null || !("code" in body)) return null;
  const c = (body as { code: unknown }).code;
  return typeof c === "string" ? c : null;
}

const NO_EXPORT_ROWS_MESSAGE =
  "There are no announced clubs with a saved class day to export yet. " +
  "Publish announcements for clubs in this season (or clear the season filter), " +
  "and make sure each club has a weekday such as Monday on its application.";

export function ScheduleExportButton({ seasonId }: Props) {
  const [pending, setPending] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [info, setInfo] = useState<string | null>(null);

  async function onClick() {
    setError(null);
    setInfo(null);
    setPending(true);
    try {
      const sp = new URLSearchParams();
      if (seasonId) sp.set("season_id", seasonId);
      // Use same-origin proxy route so downloads work in any deployment topology
      // (no reliance on browser-reachable backend base URL / CORS).
      const path = `/api/exports/semester-schedule${sp.toString() ? `?${sp.toString()}` : ""}`;
      const res = await fetch(path, { method: "GET", cache: "no-store" });
      if (!res.ok) {
        const text = await res.text();
        const parsed = text ? parseBackendErrorBody(text) : undefined;
        const code = errorCode(parsed);
        if (res.status === 404 && code === "NO_EXPORT_ROWS") {
          setInfo(NO_EXPORT_ROWS_MESSAGE);
          return;
        }
        throw new Error(messageFromBackendBody(parsed));
      }
      const blob = await res.blob();
      const cd = res.headers.get("Content-Disposition");
      let filename = "club_semester_schedule.xlsx";
      if (cd) {
        const m = /filename="([^"]+)"/.exec(cd) ?? /filename=([^;]+)/.exec(cd);
        if (m?.[1]) filename = m[1].trim();
      }
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = filename;
      document.body.appendChild(a);
      a.click();
      a.remove();
      // Revoke on a timer to avoid cancelling downloads in some browsers.
      window.setTimeout(() => URL.revokeObjectURL(url), 1000);
      setError(null);
      setInfo(null);
    } catch (e) {
      setError(e instanceof Error ? e.message : "Download failed");
    } finally {
      setPending(false);
    }
  }

  return (
    <div className="flex min-w-[12rem] flex-col gap-1">
      <button
        type="button"
        disabled={pending}
        onClick={() => void onClick()}
        className="inline-flex w-full shrink-0 items-center justify-center rounded-md border border-neutral-300 bg-white px-4 py-2 text-sm font-medium text-neutral-900 shadow-sm hover:bg-neutral-50 disabled:opacity-50 sm:w-auto"
      >
        {pending ? "Preparing…" : "Download semester schedule (Excel)"}
      </button>
      <p className="text-xs text-neutral-500">
        Announced clubs only · one sheet per weekday · rows sorted by class time text
      </p>
      {info ? <p className="text-sm text-amber-900">{info}</p> : null}
      {error ? <p className="text-sm text-red-700">{error}</p> : null}
    </div>
  );
}
