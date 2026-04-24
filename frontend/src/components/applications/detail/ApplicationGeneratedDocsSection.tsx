"use client";

import { useState } from "react";
import { Modal } from "@/components/ui/Modal";
import type { ApplicationRead, DocType, GeneratedDocumentRead } from "@/lib/types";
import { GENERATED_SLICE_DOC_TYPES } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";

type Props = {
  application: ApplicationRead;
  latestByType: Partial<Record<DocType, GeneratedDocumentRead | null | undefined>>;
};

const LABELS: Record<DocType, string> = {
  BROCHURE: "Brochure (families)",
  ANNOUNCEMENT: "Announcement (school-wide)",
  TEACHER_STATUS_EMAIL: "Teacher status email",
  SYLLABUS_PDF: "",
  DEGREE_CERTIFICATE_PDF: "",
  SAFETY_PLAN_PDF: "",
};

export function ApplicationGeneratedDocsSection({ application, latestByType }: Props) {
  const [preview, setPreview] = useState<{ title: string; body: string } | null>(null);

  const published = Boolean(application.announcement_published_at);
  const resolved = application.enrollment_decision_resolved;

  return (
    <>
      <section className="scroll-mt-24 rounded-lg border border-neutral-200 bg-white p-6 shadow-sm" id="generated">
        <h2 className="text-base font-semibold text-neutral-900">Generated documents</h2>
        <p className="mt-1 text-sm text-neutral-600">
          Deterministic Document Agent output (append-only versions). This is separate from whether an announcement
          was published to families.
        </p>

        <div className="mt-6 grid gap-4 lg:grid-cols-2">
          <div className="rounded-lg border border-teal-200 bg-teal-50/60 p-4">
            <h3 className="text-sm font-semibold text-teal-950">Latest generated drafts</h3>
            <p className="mt-1 text-xs text-teal-900/90">
              One card per slice doc type. Version increments on each generate action.
            </p>
            <ul className="mt-3 space-y-2">
              {GENERATED_SLICE_DOC_TYPES.map((t) => {
                const doc = latestByType[t] ?? null;
                return (
                  <li key={t} className="rounded-md border border-teal-100 bg-white p-3 text-sm">
                    <div className="flex items-start justify-between gap-2">
                      <div>
                        <p className="font-medium text-neutral-900">{LABELS[t]}</p>
                        {doc ? (
                          <p className="mt-1 text-xs text-neutral-600">
                            v{doc.version} · {formatDateTime(doc.created_at)}
                            {doc.llm_polish ? " · polish flag on (no-op today)" : ""}
                          </p>
                        ) : (
                          <p className="mt-1 text-xs text-neutral-500">Not generated yet.</p>
                        )}
                      </div>
                      {doc ? (
                        <button
                          type="button"
                          className="shrink-0 text-xs font-medium text-teal-800 underline"
                          onClick={() =>
                            setPreview({
                              title: doc.title,
                              body: doc.body_markdown_polished ?? doc.body_markdown,
                            })
                          }
                        >
                          Preview
                        </button>
                      ) : null}
                    </div>
                  </li>
                );
              })}
            </ul>
          </div>

          <div className="rounded-lg border border-indigo-200 bg-indigo-50/50 p-4">
            <h3 className="text-sm font-semibold text-indigo-950">Published announcement outcome</h3>
            <p className="mt-1 text-xs text-indigo-900/90">
              After human publish, workflow moves to <strong>ANNOUNCED</strong> (go) or <strong>CANCELLED</strong>{" "}
              (operational terminal). The underlying go/cancel signal remains{" "}
              <code className="rounded bg-white/80 px-1">enrollment_decision_resolved</code>.
            </p>
            <dl className="mt-3 space-y-2 text-sm text-indigo-950">
              <div>
                <dt className="text-xs font-medium uppercase text-indigo-800/80">Published?</dt>
                <dd className="font-medium">{published ? "Yes" : "No"}</dd>
              </div>
              {published ? (
                <>
                  <div>
                    <dt className="text-xs font-medium uppercase text-indigo-800/80">Published at</dt>
                    <dd>{formatDateTime(application.announcement_published_at!)}</dd>
                  </div>
                  <div>
                    <dt className="text-xs font-medium uppercase text-indigo-800/80">Published by</dt>
                    <dd>{application.announcement_published_by ?? "—"}</dd>
                  </div>
                </>
              ) : null}
              <div>
                <dt className="text-xs font-medium uppercase text-indigo-800/80">Workflow after publish</dt>
                <dd className="font-mono text-xs">{application.workflow_state}</dd>
              </div>
              <div>
                <dt className="text-xs font-medium uppercase text-indigo-800/80">Confirmed resolution</dt>
                <dd className="font-mono text-xs">{resolved ?? "—"}</dd>
              </div>
            </dl>
          </div>
        </div>
      </section>

      <Modal
        open={preview !== null}
        title={preview?.title ?? "Preview"}
        onClose={() => setPreview(null)}
        widthClassName="max-w-3xl"
        footer={
          <button
            type="button"
            className="rounded-md bg-neutral-900 px-3 py-1.5 text-sm font-medium text-white hover:bg-neutral-800"
            onClick={() => setPreview(null)}
          >
            Close
          </button>
        }
      >
        {preview ? (
          <pre className="max-h-[60vh] overflow-auto whitespace-pre-wrap rounded-md border border-neutral-200 bg-neutral-50 p-4 text-xs leading-relaxed text-neutral-800">
            {preview.body}
          </pre>
        ) : null}
      </Modal>
    </>
  );
}
