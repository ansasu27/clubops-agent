"use client";

import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import { uploadApplicationDocumentAction } from "@/app/(admin)/applications/[id]/workflow-actions";
import type { ApplicationDocumentRead, ApplicationRead, DocType } from "@/lib/types";
import { formatDateTime } from "@/lib/utils";

const REQUIRED_UPLOADS: { type: DocType; title: string; description: string }[] = [
  {
    type: "SYLLABUS_PDF",
    title: "Syllabus (PDF)",
    description: "Course syllabus for families and the committee.",
  },
  {
    type: "DEGREE_CERTIFICATE_PDF",
    title: "Degree / credential (PDF)",
    description: "Proof of relevant qualification (replaces legacy safety plan as a required intake item).",
  },
];

type Props = {
  applicationId: string;
  application: ApplicationRead;
  documents: ApplicationDocumentRead[];
};

export function ApplicationDocumentsSection({ applicationId, application, documents }: Props) {
  const router = useRouter();
  const [pending, startTransition] = useTransition();
  const [error, setError] = useState<string | null>(null);
  const [busyType, setBusyType] = useState<DocType | null>(null);

  const canUpload = application.workflow_state === "DRAFT" || application.workflow_state === "INCOMPLETE";

  const byType = (t: DocType) => documents.find((d) => d.doc_type === t);

  async function onFile(t: DocType, file: File | null) {
    if (!file) return;
    setError(null);
    setBusyType(t);
    const fd = new FormData();
    fd.set("doc_type", t);
    fd.set("file", file);
    startTransition(async () => {
      const res = await uploadApplicationDocumentAction(applicationId, fd);
      setBusyType(null);
      if (!res.ok) {
        setError(res.message);
        return;
      }
      router.refresh();
    });
  }

  return (
    <section className="scroll-mt-24 rounded-lg border border-neutral-200 bg-white p-6 shadow-sm" id="documents">
      <h2 className="text-base font-semibold text-neutral-900">Documents</h2>
      <p className="mt-1 text-sm text-neutral-600">
        Required PDFs for intake: syllabus and degree/credential. Legacy <code className="text-xs">SAFETY_PLAN_PDF</code>{" "}
        uploads are no longer required here. Backend accepts <strong>application/pdf</strong> only, in{" "}
        <strong>DRAFT</strong> or <strong>INCOMPLETE</strong>.
      </p>
      {!canUpload ? (
        <p className="mt-3 rounded-md bg-amber-50 px-3 py-2 text-sm text-amber-950">
          Upload/replace is disabled in <code className="font-mono text-xs">{application.workflow_state}</code> —
          workflow advanced past draft.
        </p>
      ) : null}
      {error ? <p className="mt-3 text-sm text-red-700">{error}</p> : null}
      <ul className="mt-4 divide-y divide-neutral-100 rounded-lg border border-neutral-100">
        {REQUIRED_UPLOADS.map(({ type: t, title, description }) => {
          const row = byType(t);
          return (
            <li key={t} className="flex flex-col gap-3 px-4 py-4 sm:flex-row sm:items-center sm:justify-between">
              <div>
                <p className="font-medium text-neutral-900">{title}</p>
                <p className="mt-0.5 text-xs text-neutral-500">{description}</p>
                <p className="mt-1 font-mono text-[10px] text-neutral-400">{t}</p>
                {row ? (
                  <p className="mt-1 text-xs text-neutral-600">
                    {row.original_filename} · {(row.size_bytes / 1024).toFixed(1)} KB ·{" "}
                    {formatDateTime(row.uploaded_at)}
                  </p>
                ) : (
                  <p className="mt-1 text-xs text-amber-800">Missing — upload a PDF to clear intake.</p>
                )}
              </div>
              <label className="inline-flex cursor-pointer items-center gap-2">
                <span className="rounded-md border border-neutral-300 bg-neutral-50 px-3 py-1.5 text-xs font-medium text-neutral-800 hover:bg-neutral-100">
                  {row ? "Replace PDF" : "Upload PDF"}
                </span>
                <input
                  type="file"
                  accept="application/pdf"
                  className="hidden"
                  disabled={!canUpload || pending}
                  onChange={(e) => {
                    const f = e.target.files?.[0] ?? null;
                    e.target.value = "";
                    void onFile(t, f);
                  }}
                />
                {busyType === t ? <span className="text-xs text-neutral-500">Uploading…</span> : null}
              </label>
            </li>
          );
        })}
      </ul>
    </section>
  );
}
