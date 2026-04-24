import type { ApplicationRead, IntakeRunRead } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";

type Props = {
  application: ApplicationRead;
  latestIntake: IntakeRunRead | null;
};

export function ApplicationIntakeSection({ application, latestIntake }: Props) {
  const snap = application.latest_intake_is_complete;

  return (
    <section className="scroll-mt-24 rounded-lg border border-neutral-200 bg-white p-6 shadow-sm" id="intake">
      <h2 className="text-base font-semibold text-neutral-900">Intake & exceptions</h2>
      <p className="mt-1 text-sm text-neutral-600">
        Latest intake snapshot on the application row:{" "}
        <code className="rounded bg-neutral-100 px-1 text-xs">latest_intake_is_complete</code> ={" "}
        {snap === null ? "null (no run yet)" : String(snap)}.
      </p>
      {!latestIntake ? (
        <p className="mt-4 text-sm text-neutral-500">No intake run recorded on this aggregate yet.</p>
      ) : (
        <div className="mt-4 space-y-4">
          <p className="text-xs text-neutral-500">Run at {formatDateTime(latestIntake.created_at)}</p>
          <div className="rounded-md border border-neutral-100 bg-neutral-50 p-4 text-sm">
            <p className="font-medium text-neutral-900">Output</p>
            <ul className="mt-2 list-inside list-disc space-y-1 text-neutral-700">
              <li>Complete: {String(latestIntake.output.is_complete)}</li>
              <li>Missing fields: {latestIntake.output.missing_required_fields.join(", ") || "—"}</li>
              <li>Missing docs: {latestIntake.output.missing_required_doc_types.join(", ") || "—"}</li>
            </ul>
            {latestIntake.output.field_errors.length > 0 ? (
              <div className="mt-3">
                <p className="text-xs font-semibold uppercase text-red-800">Field errors</p>
                <ul className="mt-1 space-y-1 text-xs text-red-900">
                  {latestIntake.output.field_errors.map((e, i) => (
                    <li key={i}>
                      <span className="font-mono">{e.field_key}</span>: {e.message}
                    </li>
                  ))}
                </ul>
              </div>
            ) : null}
            {latestIntake.output.risk_flags.length > 0 ? (
              <div className="mt-3">
                <p className="text-xs font-semibold uppercase text-amber-900">Risk flags</p>
                <ul className="mt-1 space-y-1 text-xs text-amber-950">
                  {latestIntake.output.risk_flags.map((r, i) => (
                    <li key={i}>
                      {r.code}: {r.message}
                    </li>
                  ))}
                </ul>
              </div>
            ) : null}
          </div>
        </div>
      )}
    </section>
  );
}
