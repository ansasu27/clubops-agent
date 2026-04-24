import type { ApplicationRead, EnrollmentDecisionRead, EnrollmentRecommendation } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";

type Props = {
  application: ApplicationRead;
  latestDecision: EnrollmentDecisionRead | null;
};

const METRIC_LABELS: Record<string, string> = {
  minimum_required_students: "Minimum students required (from cost plan)",
  enrollment_count: "Students signed up",
  half_minimum_exclusive_cutoff: "Half of that minimum (decision midpoint)",
  target_size: "Earlier roster target (legacy snapshot only)",
  half_target_exclusive_cutoff: "Half of legacy target (legacy only)",
};

const REASON_LABELS: Record<string, string> = {
  MINIMUM_MET: "Enough students signed up to meet the minimum from the cost plan.",
  TARGET_MET: "Enough students signed up to meet the earlier threshold (legacy rule).",
  SHORT_BY_1_OR_2: "You are only one or two students short of the minimum.",
  BELOW_HALF_MINIMUM_REQUIRED: "Sign-ups are well under half of the minimum required by the cost plan.",
  BELOW_HALF_TARGET: "Sign-ups are well under half of an older roster target (legacy rule).",
  COMMITTEE_REMAINING_GAP: "Results sit in a gray zone — the committee should decide next steps.",
};

const METRIC_DISPLAY_ORDER = [
  "minimum_required_students",
  "enrollment_count",
  "target_size",
  "half_minimum_exclusive_cutoff",
  "half_target_exclusive_cutoff",
] as const;

function metricLabel(key: string): string {
  return METRIC_LABELS[key] ?? "Additional detail from an older run";
}

function reasonSentence(code: string): string {
  if (code in REASON_LABELS) {
    return REASON_LABELS[code as keyof typeof REASON_LABELS];
  }
  return "The system recorded an outcome reason that is not described in this screen. See the full packet or contact an administrator if you need the technical reference.";
}

function recommendationLabel(value: EnrollmentRecommendation): string {
  switch (value) {
    case "OPEN":
      return "Proceed — offering can open";
    case "CANCEL":
      return "Do not run — cancel the offering";
    case "COMMITTEE":
      return "Committee decision needed";
    default:
      return value;
  }
}

function orderedMetricEntries(metrics: Record<string, number>): [string, number][] {
  const keys = Object.keys(metrics);
  const primary = METRIC_DISPLAY_ORDER.filter((k) => keys.includes(k));
  const rest = keys.filter((k) => !primary.includes(k as (typeof METRIC_DISPLAY_ORDER)[number]));
  return [...primary, ...rest].map((k) => [k, metrics[k] as number]);
}

export function ApplicationEnrollmentSection({ application, latestDecision }: Props) {
  return (
    <section className="scroll-mt-24 rounded-lg border border-neutral-200 bg-white p-6 shadow-sm" id="enrollment">
      <h2 className="text-base font-semibold text-neutral-900">Enrollment</h2>
      <p className="mt-1 text-sm text-neutral-600">
        The enrollment check compares sign-ups to the <strong>minimum number of students</strong> produced by the cost
        plan (not a separate teacher-chosen roster cap). The row below shows the latest saved values on this
        application.
      </p>
      <dl className="mt-4 grid gap-3 sm:grid-cols-2">
        <div className="rounded-md border border-neutral-100 bg-neutral-50 p-3">
          <dt className="text-xs font-medium uppercase text-neutral-500">Students signed up</dt>
          <dd className="mt-1 text-lg font-semibold text-neutral-900">{application.enrollment_count}</dd>
        </div>
        <div className="rounded-md border border-neutral-100 bg-neutral-50 p-3">
          <dt className="text-xs font-medium uppercase text-neutral-500">Minimum required (cost plan)</dt>
          <dd className="mt-1 text-lg font-semibold text-neutral-900">
            {application.minimum_required_students ?? "—"}
          </dd>
        </div>
        <div className="rounded-md border border-neutral-100 bg-neutral-50 p-3 sm:col-span-2">
          <dt className="text-xs font-medium uppercase text-neutral-500">Latest system recommendation</dt>
          <dd className="mt-1 text-lg font-semibold text-neutral-900">
            {application.latest_enrollment_recommendation
              ? recommendationLabel(application.latest_enrollment_recommendation)
              : "—"}
          </dd>
        </div>
      </dl>
      {!latestDecision ? (
        <p className="mt-4 text-sm text-neutral-500">No enrollment decision run saved yet.</p>
      ) : (
        <div className="mt-4 rounded-md border border-neutral-100 p-4">
          <p className="text-xs text-neutral-500">Most recent saved run · {formatDateTime(latestDecision.created_at)}</p>
          <div className="mt-2 text-sm text-neutral-800">
            <p>
              <span className="font-medium">Recommendation:</span>{" "}
              {recommendationLabel(latestDecision.output.recommended_decision)}
            </p>
            {latestDecision.output.borderline ? (
              <p className="mt-1 text-xs text-amber-800">This outcome is borderline — double-check before you confirm.</p>
            ) : null}
            {latestDecision.output.reason_codes.length > 0 ? (
              <div className="mt-3">
                <p className="text-xs font-medium uppercase text-neutral-500">Why this recommendation</p>
                <ul className="mt-1 list-inside list-disc text-sm text-neutral-700">
                  {latestDecision.output.reason_codes.map((c) => (
                    <li key={c}>{reasonSentence(c)}</li>
                  ))}
                </ul>
              </div>
            ) : null}
            <div className="mt-3">
              <p className="text-xs font-medium uppercase text-neutral-500">Numbers used in that check</p>
              <dl className="mt-1 space-y-2 text-sm text-neutral-700">
                {orderedMetricEntries(latestDecision.output.metrics as Record<string, number>).map(([k, v]) => (
                  <div key={k}>
                    <dt className="text-xs text-neutral-500">{metricLabel(k)}</dt>
                    <dd className="mt-0.5 tabular-nums text-neutral-900">
                      {typeof v === "number" && !Number.isInteger(v) ? v.toFixed(2) : String(v)}
                    </dd>
                  </div>
                ))}
              </dl>
            </div>
          </div>
        </div>
      )}
    </section>
  );
}
