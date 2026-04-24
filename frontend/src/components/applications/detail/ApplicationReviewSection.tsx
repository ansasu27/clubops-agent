import { reviewStructured, type ApplicationRead, type ReviewSummaryRead } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";

type Props = {
  application: ApplicationRead;
  latestReview: ReviewSummaryRead | null;
};

function fmtMoney(n: number | null | undefined): string {
  if (n == null) return "—";
  return `$${n}`;
}

function scheduleSummary(a: ApplicationRead): string {
  const parts = [a.class_day_of_week, a.class_time_text].filter(Boolean);
  if (parts.length === 0) return "—";
  return parts.join(" · ");
}

/**
 * Current application row — reflects active cost-planning semantics (not legacy teacher target).
 */
function ProposalAndCostPlanningPanel({ application: a }: { application: ApplicationRead }) {
  return (
    <div className="mt-3 rounded-md border border-neutral-200 bg-white p-4">
      <p className="text-xs font-medium uppercase tracking-wide text-neutral-500">Proposal & cost planning</p>
      <p className="mt-1 text-xs text-neutral-600">
        Figures below follow the session-based cost plan. Enrollment decisions use{" "}
        <strong>minimum required students</strong> as the threshold.
      </p>
      <dl className="mt-3 space-y-3 text-sm text-neutral-800">
        <div>
          <dt className="text-xs font-medium text-neutral-500">Schedule</dt>
          <dd className="mt-0.5 font-medium">{scheduleSummary(a)}</dd>
          {a.meeting_schedule_text ? (
            <dd className="mt-1 text-xs text-neutral-600">Notes: {a.meeting_schedule_text}</dd>
          ) : null}
        </div>
        <div>
          <dt className="text-xs font-medium text-neutral-500">Session count</dt>
          <dd className="mt-0.5">{a.session_count ?? "—"}</dd>
        </div>
        <div>
          <dt className="text-xs font-medium text-neutral-500">Teacher cost total</dt>
          <dd className="mt-0.5">{fmtMoney(a.teacher_cost_total)}</dd>
        </div>
        <div>
          <dt className="text-xs font-medium text-neutral-500">Total cost (with markup)</dt>
          <dd className="mt-0.5">{fmtMoney(a.total_cost)}</dd>
        </div>
        <div>
          <dt className="text-xs font-medium text-neutral-500">Minimum required students</dt>
          <dd className="mt-0.5 font-medium text-neutral-900">{a.minimum_required_students ?? "—"}</dd>
        </div>
        <div>
          <dt className="text-xs font-medium text-neutral-500">Calculated per-student fee</dt>
          <dd className="mt-0.5">{fmtMoney(a.calculated_fee_amount)}</dd>
        </div>
        <div>
          <dt className="text-xs font-medium text-neutral-500">Course outline</dt>
          <dd className="mt-0.5 whitespace-pre-wrap text-neutral-800">{a.course_outline?.trim() || "—"}</dd>
        </div>
        <div>
          <dt className="text-xs font-medium text-neutral-500">Required materials</dt>
          <dd className="mt-0.5 whitespace-pre-wrap text-neutral-800">{a.required_materials?.trim() || "—"}</dd>
        </div>
        <div>
          <dt className="text-xs font-medium text-neutral-500">Location / room</dt>
          <dd className="mt-0.5">{a.room_or_location_text}</dd>
        </div>
      </dl>
    </div>
  );
}

export function ApplicationReviewSection({ application, latestReview }: Props) {
  const structured = reviewStructured(latestReview);

  return (
    <section className="scroll-mt-24 rounded-lg border border-neutral-200 bg-white p-6 shadow-sm" id="review">
      <h2 className="text-base font-semibold text-neutral-900">Review</h2>
      <p className="mt-1 text-sm text-neutral-600">
        Committee context combines the latest saved proposal (below) with the most recent review packet snapshot and
        full markdown.
      </p>

      <ProposalAndCostPlanningPanel application={application} />

      {!latestReview ? (
        <p className="mt-4 text-sm text-neutral-500">No review summary on file for this application.</p>
      ) : (
        <div className="mt-4 space-y-4">
          <p className="text-xs text-neutral-500">
            Packet version {latestReview.version} · {formatDateTime(latestReview.created_at)}
          </p>
          {structured ? (
            <div className="rounded-md border border-neutral-100 bg-neutral-50 p-4">
              <p className="text-sm font-semibold text-neutral-900">{structured.headline}</p>
              {structured.missing_or_risks.length > 0 ? (
                <div className="mt-3">
                  <p className="text-xs font-medium uppercase text-amber-800">Missing / risks</p>
                  <ul className="mt-1 list-inside list-disc text-sm text-amber-950">
                    {structured.missing_or_risks.map((x, i) => (
                      <li key={i}>{x}</li>
                    ))}
                  </ul>
                </div>
              ) : null}
              {structured.open_questions.length > 0 ? (
                <div className="mt-3">
                  <p className="text-xs font-medium uppercase text-neutral-500">Open questions</p>
                  <ul className="mt-1 list-inside list-disc text-sm text-neutral-800">
                    {structured.open_questions.map((x, i) => (
                      <li key={i}>{x}</li>
                    ))}
                  </ul>
                </div>
              ) : null}
            </div>
          ) : (
            <p className="text-sm text-amber-800">
              Structured review payload missing or under an unexpected key — see markdown below.
            </p>
          )}
          <div>
            <p className="text-xs font-medium uppercase text-neutral-500">Full packet (markdown)</p>
            <pre className="mt-2 max-h-64 overflow-auto rounded-md border border-neutral-200 bg-neutral-900/5 p-3 text-xs text-neutral-800 whitespace-pre-wrap">
              {latestReview.markdown}
            </pre>
          </div>
        </div>
      )}
    </section>
  );
}
