"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { ApplicationDocumentsSection } from "@/components/applications/detail/ApplicationDocumentsSection";
import { ApplicationEnrollmentSection } from "@/components/applications/detail/ApplicationEnrollmentSection";
import { ApplicationGeneratedDocsSection } from "@/components/applications/detail/ApplicationGeneratedDocsSection";
import { ApplicationIntakeSection } from "@/components/applications/detail/ApplicationIntakeSection";
import { ApplicationOverviewSection } from "@/components/applications/detail/ApplicationOverviewSection";
import { ApplicationReviewSection } from "@/components/applications/detail/ApplicationReviewSection";
import { ApplicationTimelineSection } from "@/components/applications/detail/ApplicationTimelineSection";
import { WorkflowActionPanel } from "@/components/applications/detail/WorkflowActionPanel";
import type { ApplicationAggregate } from "@/lib/types";

const SECTIONS = [
  { href: "#overview", label: "Overview" },
  { href: "#documents", label: "Documents" },
  { href: "#intake", label: "Intake" },
  { href: "#review", label: "Review" },
  { href: "#enrollment", label: "Enrollment" },
  { href: "#generated", label: "Generated" },
  { href: "#timeline", label: "Timeline" },
] as const;

type Props = {
  applicationId: string;
  initialAggregate: ApplicationAggregate;
};

export function ApplicationDetailClient({ applicationId, initialAggregate }: Props) {
  const [aggregate, setAggregate] = useState<ApplicationAggregate>(initialAggregate);

  useEffect(() => {
    setAggregate(initialAggregate);
  }, [initialAggregate]);

  const app = aggregate.application;

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <Link href="/applications" className="text-sm font-medium text-neutral-600 hover:text-neutral-900">
          ← Applications
        </Link>
        <nav className="flex flex-wrap gap-2 text-xs font-medium text-neutral-600" aria-label="Page sections">
          {SECTIONS.map((s) => (
            <a key={s.href} href={s.href} className="rounded-full border border-neutral-200 px-2 py-1 hover:bg-neutral-50">
              {s.label}
            </a>
          ))}
        </nav>
      </div>

      <div className="grid gap-8 lg:grid-cols-[minmax(0,1fr)_280px]">
        <div className="min-w-0 space-y-10">
          <ApplicationOverviewSection application={app} />
          <ApplicationDocumentsSection
            applicationId={applicationId}
            application={app}
            documents={aggregate.documents}
          />
          <ApplicationIntakeSection application={app} latestIntake={aggregate.latest_intake_run} />
          <ApplicationReviewSection application={app} latestReview={aggregate.latest_review_summary} />
          <ApplicationEnrollmentSection application={app} latestDecision={aggregate.latest_enrollment_decision} />
          <ApplicationGeneratedDocsSection application={app} latestByType={aggregate.latest_generated_documents} />
          <ApplicationTimelineSection events={aggregate.workflow_timeline} />
        </div>
        <WorkflowActionPanel applicationId={applicationId} application={app} />
      </div>
    </div>
  );
}
