"use client";

import { useCallback, useMemo } from "react";
import { usePathname, useRouter, useSearchParams } from "next/navigation";
import type { Season } from "@/lib/types";
import { WORKFLOW_STATES } from "@/lib/types";

type Props = {
  seasons: Season[];
};

export function ApplicationsFilters({ seasons }: Props) {
  const router = useRouter();
  const pathname = usePathname();
  const searchParams = useSearchParams();

  const seasonId = searchParams.get("season_id") ?? "";
  const workflowState = searchParams.get("workflow_state") ?? "";

  const setQuery = useCallback(
    (next: { season_id?: string; workflow_state?: string }) => {
      const sp = new URLSearchParams(searchParams.toString());
      const s = next.season_id !== undefined ? next.season_id : seasonId;
      const w = next.workflow_state !== undefined ? next.workflow_state : workflowState;
      if (s) sp.set("season_id", s);
      else sp.delete("season_id");
      if (w) sp.set("workflow_state", w);
      else sp.delete("workflow_state");
      const q = sp.toString();
      router.push(q ? `${pathname}?${q}` : pathname);
    },
    [pathname, router, searchParams, seasonId, workflowState]
  );

  const hasFilters = useMemo(() => Boolean(seasonId || workflowState), [seasonId, workflowState]);

  return (
    <div className="flex flex-wrap items-end gap-4 rounded-lg border border-neutral-200 bg-neutral-50/80 p-4">
      <div className="flex flex-col gap-1">
        <label htmlFor="filter-season" className="text-xs font-medium text-neutral-600">
          Season
        </label>
        <select
          id="filter-season"
          className="min-w-[12rem] rounded-md border border-neutral-300 bg-white px-2 py-1.5 text-sm text-neutral-900 shadow-sm"
          value={seasonId}
          onChange={(e) => setQuery({ season_id: e.target.value })}
        >
          <option value="">All seasons</option>
          {seasons.map((s) => (
            <option key={s.id} value={s.id}>
              {s.label}
            </option>
          ))}
        </select>
      </div>
      <div className="flex flex-col gap-1">
        <label htmlFor="filter-state" className="text-xs font-medium text-neutral-600">
          Workflow state
        </label>
        <select
          id="filter-state"
          className="min-w-[14rem] rounded-md border border-neutral-300 bg-white px-2 py-1.5 text-sm text-neutral-900 shadow-sm"
          value={workflowState}
          onChange={(e) => setQuery({ workflow_state: e.target.value })}
        >
          <option value="">Any state</option>
          {WORKFLOW_STATES.map((st) => (
            <option key={st} value={st}>
              {st}
            </option>
          ))}
        </select>
      </div>
      {hasFilters ? (
        <button
          type="button"
          onClick={() => router.push(pathname)}
          className="rounded-md border border-neutral-300 bg-white px-3 py-1.5 text-sm font-medium text-neutral-800 hover:bg-neutral-100"
        >
          Clear filters
        </button>
      ) : null}
    </div>
  );
}
