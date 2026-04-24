import { WorkflowStateBadge } from "@/components/workflow/WorkflowStateBadge";
import type { WorkflowEventRead } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";

type Props = { events: WorkflowEventRead[] };

export function ApplicationTimelineSection({ events }: Props) {
  const sorted = [...events].sort(
    (a, b) => new Date(a.created_at).getTime() - new Date(b.created_at).getTime()
  );

  return (
    <section className="scroll-mt-24 rounded-lg border border-neutral-200 bg-white p-6 shadow-sm" id="timeline">
      <h2 className="text-base font-semibold text-neutral-900">Workflow timeline</h2>
      <p className="mt-1 text-sm text-neutral-600">Append-only workflow events from the aggregate.</p>
      {sorted.length === 0 ? (
        <p className="mt-4 text-sm text-neutral-500">No events yet.</p>
      ) : (
        <ol className="mt-6 space-y-4 border-l border-neutral-200 pl-6">
          {sorted.map((ev) => (
            <li key={ev.id} className="relative">
              <span className="absolute -left-[29px] top-1.5 h-2.5 w-2.5 rounded-full border-2 border-white bg-neutral-400 ring-1 ring-neutral-200" />
              <div className="flex flex-wrap items-center gap-2">
                <span className="font-mono text-xs text-neutral-500">{formatDateTime(ev.created_at)}</span>
                <span className="rounded bg-neutral-100 px-2 py-0.5 text-xs font-medium text-neutral-800">
                  {ev.event_type}
                </span>
                <span className="text-xs text-neutral-500">actor: {ev.actor}</span>
              </div>
              <div className="mt-2 flex flex-wrap items-center gap-2 text-xs text-neutral-600">
                {ev.from_state ? (
                  <>
                    <WorkflowStateBadge state={ev.from_state} />
                    <span>→</span>
                  </>
                ) : null}
                <WorkflowStateBadge state={ev.to_state} />
              </div>
              <details className="mt-2">
                <summary className="cursor-pointer text-xs font-medium text-neutral-500 hover:text-neutral-800">
                  Payload
                </summary>
                <pre className="mt-2 max-h-40 overflow-auto rounded-md bg-neutral-900/5 p-2 text-[11px] text-neutral-800">
                  {JSON.stringify(ev.payload_json, null, 2)}
                </pre>
              </details>
            </li>
          ))}
        </ol>
      )}
    </section>
  );
}
