import { WorkflowStateBadge } from "@/components/workflow/WorkflowStateBadge";
import { formatDateTime } from "@/lib/utils";
import type { ApplicationRead } from "@/lib/types";

type Props = { application: ApplicationRead };

function fmtMoney(n: number | null | undefined): string {
  if (n == null) return "—";
  return `$${n}`;
}

export function ApplicationOverviewSection({ application }: Props) {
  const a = application;
  return (
    <section className="scroll-mt-24 rounded-lg border border-neutral-200 bg-white p-6 shadow-sm" id="overview">
      <h2 className="text-base font-semibold text-neutral-900">Overview</h2>
      <p className="mt-1 text-sm text-neutral-600">
        Core application record. <strong>Workflow state</strong> tracks human checkpoints; for enrollment outcomes
        after confirmation, also read <code className="rounded bg-neutral-100 px-1 text-xs">enrollment_decision_resolved</code>.
      </p>
      <dl className="mt-6 grid gap-4 sm:grid-cols-2">
        <div>
          <dt className="text-xs font-medium uppercase tracking-wide text-neutral-500">Club</dt>
          <dd className="mt-1 text-sm font-medium text-neutral-900">{a.proposed_club_name}</dd>
        </div>
        <div>
          <dt className="text-xs font-medium uppercase tracking-wide text-neutral-500">Workflow</dt>
          <dd className="mt-1">
            <WorkflowStateBadge state={a.workflow_state} />
          </dd>
        </div>
        <div>
          <dt className="text-xs font-medium uppercase tracking-wide text-neutral-500">Teacher</dt>
          <dd className="mt-1 text-sm text-neutral-800">
            {a.teacher_name}
            <div className="text-xs text-neutral-500">{a.teacher_email}</div>
          </dd>
        </div>
        <div>
          <dt className="text-xs font-medium uppercase tracking-wide text-neutral-500">Season id</dt>
          <dd className="mt-1 font-mono text-xs text-neutral-700">{a.season_id}</dd>
        </div>
        <div className="sm:col-span-2">
          <dt className="text-xs font-medium uppercase tracking-wide text-neutral-500">Schedule & location</dt>
          <dd className="mt-1 text-sm text-neutral-800">
            <span className="font-medium">{a.class_day_of_week ?? "—"}</span>
            {a.class_time_text ? (
              <>
                {" "}
                · <span>{a.class_time_text}</span>
              </>
            ) : null}
          </dd>
          {a.meeting_schedule_text ? (
            <dd className="mt-1 text-xs text-neutral-600">
              <span className="font-medium text-neutral-500">Notes: </span>
              {a.meeting_schedule_text}
            </dd>
          ) : null}
          <dd className="mt-1 text-sm text-neutral-700">{a.room_or_location_text}</dd>
        </div>
        {(a.course_outline || a.required_materials) && (
          <div className="sm:col-span-2">
            <dt className="text-xs font-medium uppercase tracking-wide text-neutral-500">Course & materials</dt>
            {a.course_outline ? (
              <dd className="mt-1 whitespace-pre-wrap text-sm text-neutral-800">{a.course_outline}</dd>
            ) : null}
            {a.required_materials ? (
              <dd className="mt-2 whitespace-pre-wrap text-sm text-neutral-700">
                <span className="text-xs font-medium uppercase text-neutral-500">Materials: </span>
                {a.required_materials}
              </dd>
            ) : null}
          </div>
        )}
        <div>
          <dt className="text-xs font-medium uppercase tracking-wide text-neutral-500">Dates</dt>
          <dd className="mt-1 text-sm text-neutral-800">
            {a.start_date} → {a.end_date}
          </dd>
        </div>
        <div>
          <dt className="text-xs font-medium uppercase tracking-wide text-neutral-500">Cost planning</dt>
          <dd className="mt-1 space-y-0.5 text-sm text-neutral-800">
            <div>
              Sessions: <span className="font-mono">{a.session_count ?? "—"}</span>
            </div>
            <div>Teacher cost total: {fmtMoney(a.teacher_cost_total)}</div>
            <div>Total cost (with markup): {fmtMoney(a.total_cost)}</div>
            <div>Minimum students (break-even): {a.minimum_required_students ?? "—"}</div>
            <div>Calculated fee (per student): {fmtMoney(a.calculated_fee_amount)}</div>
          </dd>
        </div>
        <div>
          <dt className="text-xs font-medium uppercase text-neutral-500">Enrollment vs minimum (cost plan)</dt>
          <dd className="mt-1 text-sm text-neutral-800">
            <span className="font-medium">{a.enrollment_count}</span> enrolled · minimum required{" "}
            <span className="font-medium">{a.minimum_required_students ?? "—"}</span>
          </dd>
          <dd className="mt-1 text-xs text-neutral-600">
            Per-student fee (plan): {fmtMoney(a.calculated_fee_amount ?? a.fee_amount)}
            {a.target_size != null ? (
              <span className="block text-neutral-500">
                Legacy <code className="text-[10px]">target_size</code> on row: {a.target_size} (informational)
              </span>
            ) : null}
          </dd>
        </div>
        <div>
          <dt className="text-xs font-medium uppercase tracking-wide text-neutral-500">Enrollment resolution</dt>
          <dd className="mt-1 text-sm text-neutral-800">
            {a.enrollment_decision_resolved ?? "—"}
            {a.enrollment_resolution_confirmed_at ? (
              <span className="block text-xs text-neutral-500">
                Confirmed {formatDateTime(a.enrollment_resolution_confirmed_at)}
              </span>
            ) : null}
          </dd>
        </div>
        <div>
          <dt className="text-xs font-medium uppercase tracking-wide text-neutral-500">Announcement published</dt>
          <dd className="mt-1 text-sm text-neutral-800">
            {a.announcement_published_at ? (
              <>
                {formatDateTime(a.announcement_published_at)}
                {a.announcement_published_by ? (
                  <span className="block text-xs text-neutral-500">by {a.announcement_published_by}</span>
                ) : null}
              </>
            ) : (
              "Not published"
            )}
          </dd>
        </div>
        <div>
          <dt className="text-xs font-medium uppercase tracking-wide text-neutral-500">Updated</dt>
          <dd className="mt-1 text-sm text-neutral-700">{formatDateTime(a.updated_at)}</dd>
        </div>
      </dl>
    </section>
  );
}
