"use server";

import { revalidatePath } from "next/cache";

import { fetchBackend, messageFromBackendBody, parseBackendErrorBody, postJson } from "@/lib/backend-http";
import type { CommitteeDecision, EnrollmentHumanResolution } from "@/lib/types";

export type WorkflowActionResult = { ok: true } | { ok: false; message: string };

function revalidateApplicationViews(applicationId: string) {
  revalidatePath(`/applications/${applicationId}`);
  revalidatePath("/applications");
  revalidatePath("/dashboard");
}

function fail(e: unknown): WorkflowActionResult {
  return { ok: false, message: e instanceof Error ? e.message : "Request failed" };
}

export async function submitApplicationAction(applicationId: string, actor: string): Promise<WorkflowActionResult> {
  try {
    await postJson(`/applications/${applicationId}/actions/submit`, { actor });
    revalidateApplicationViews(applicationId);
    return { ok: true };
  } catch (e) {
    return fail(e);
  }
}

export async function uploadApplicationDocumentAction(
  applicationId: string,
  formData: FormData
): Promise<WorkflowActionResult> {
  try {
    const res = await fetchBackend(`/applications/${applicationId}/documents`, {
      method: "POST",
      body: formData,
    });
    const text = await res.text();
    if (!res.ok) {
      const parsed = text ? parseBackendErrorBody(text) : undefined;
      return { ok: false, message: messageFromBackendBody(parsed) };
    }
    revalidateApplicationViews(applicationId);
    return { ok: true };
  } catch (e) {
    return fail(e);
  }
}

export async function committeeConfirmAction(
  applicationId: string,
  body: { decision: CommitteeDecision; notes: string; confirmation: { acknowledged: boolean; acknowledged_by: string } }
): Promise<WorkflowActionResult> {
  try {
    await postJson(`/applications/${applicationId}/actions/committee-confirm`, body);
    revalidateApplicationViews(applicationId);
    return { ok: true };
  } catch (e) {
    return fail(e);
  }
}

export async function authorizeEnrollmentAction(
  applicationId: string,
  confirmation: { acknowledged: boolean; acknowledged_by: string }
): Promise<WorkflowActionResult> {
  try {
    await postJson(`/applications/${applicationId}/actions/authorize-enrollment`, { confirmation });
    revalidateApplicationViews(applicationId);
    return { ok: true };
  } catch (e) {
    return fail(e);
  }
}

export async function openEnrollmentAction(
  applicationId: string,
  confirmation: { acknowledged: boolean; acknowledged_by: string }
): Promise<WorkflowActionResult> {
  try {
    await postJson(`/applications/${applicationId}/actions/open-enrollment`, { confirmation });
    revalidateApplicationViews(applicationId);
    return { ok: true };
  } catch (e) {
    return fail(e);
  }
}

export async function closeEnrollmentAction(
  applicationId: string,
  confirmation: { acknowledged: boolean; acknowledged_by: string }
): Promise<WorkflowActionResult> {
  try {
    await postJson(`/applications/${applicationId}/actions/close-enrollment`, { confirmation });
    revalidateApplicationViews(applicationId);
    return { ok: true };
  } catch (e) {
    return fail(e);
  }
}

export async function setEnrollmentCountAction(
  applicationId: string,
  body: { enrollment_count: number; confirmation: { acknowledged: boolean; acknowledged_by: string } }
): Promise<WorkflowActionResult> {
  try {
    await postJson(`/applications/${applicationId}/actions/set-enrollment-count`, body);
    revalidateApplicationViews(applicationId);
    return { ok: true };
  } catch (e) {
    return fail(e);
  }
}

export async function runEnrollmentDecisionAction(
  applicationId: string,
  actor: string
): Promise<WorkflowActionResult> {
  try {
    await postJson(`/applications/${applicationId}/actions/run-enrollment-decision`, { actor });
    revalidateApplicationViews(applicationId);
    return { ok: true };
  } catch (e) {
    return fail(e);
  }
}

export async function confirmEnrollmentRecommendationAction(
  applicationId: string,
  body: { notes: string; confirmation: { acknowledged: boolean; acknowledged_by: string } }
): Promise<WorkflowActionResult> {
  try {
    await postJson(`/applications/${applicationId}/actions/confirm-enrollment-recommendation`, body);
    revalidateApplicationViews(applicationId);
    return { ok: true };
  } catch (e) {
    return fail(e);
  }
}

export async function resolveCommitteeEnrollmentAction(
  applicationId: string,
  body: {
    resolution: EnrollmentHumanResolution;
    notes: string;
    confirmation: { acknowledged: boolean; acknowledged_by: string };
  }
): Promise<WorkflowActionResult> {
  try {
    await postJson(`/applications/${applicationId}/actions/resolve-committee-enrollment`, body);
    revalidateApplicationViews(applicationId);
    return { ok: true };
  } catch (e) {
    return fail(e);
  }
}

export async function generateDocumentsAction(
  applicationId: string,
  body: {
    polish_with_llm: boolean;
    confirmation: { acknowledged: boolean; acknowledged_by: string };
  }
): Promise<WorkflowActionResult> {
  try {
    await postJson(`/applications/${applicationId}/actions/generate-documents`, body);
    revalidateApplicationViews(applicationId);
    return { ok: true };
  } catch (e) {
    return fail(e);
  }
}

export async function publishAnnouncementAction(
  applicationId: string,
  confirmation: { acknowledged: boolean; acknowledged_by: string }
): Promise<WorkflowActionResult> {
  try {
    await postJson(`/applications/${applicationId}/actions/publish-announcement`, { confirmation });
    revalidateApplicationViews(applicationId);
    return { ok: true };
  } catch (e) {
    return fail(e);
  }
}

export async function cancelOperationalAction(
  applicationId: string,
  body: { notes: string; confirmation: { acknowledged: boolean; acknowledged_by: string } }
): Promise<WorkflowActionResult> {
  try {
    await postJson(`/applications/${applicationId}/actions/cancel-operational`, body);
    revalidateApplicationViews(applicationId);
    return { ok: true };
  } catch (e) {
    return fail(e);
  }
}
