import type { ApplicationAggregate, ApplicationRead, Season } from "@/lib/types";

/**
 * Base URL for the FastAPI app, including `/api/v1` prefix.
 * Server components read `CLUBOPS_API_BASE_URL`; public fallback matches local backend README.
 */
export function getApiBaseUrl(): string {
  const raw =
    process.env.CLUBOPS_API_BASE_URL ??
    process.env.NEXT_PUBLIC_CLUBOPS_API_BASE_URL ??
    "http://127.0.0.1:8000/api/v1";
  return raw.replace(/\/$/, "");
}

export class ApiError extends Error {
  constructor(
    message: string,
    public status: number,
    public body?: unknown
  ) {
    super(message);
    this.name = "ApiError";
  }
}

function parseErrorPayload(text: string): unknown {
  try {
    return JSON.parse(text) as unknown;
  } catch {
    return text;
  }
}

export async function getJson<T>(path: string): Promise<T> {
  const base = getApiBaseUrl();
  const url = path.startsWith("http") ? path : `${base}${path.startsWith("/") ? path : `/${path}`}`;
  const res = await fetch(url, { cache: "no-store" });
  const text = await res.text();
  if (!res.ok) {
    const body = text ? parseErrorPayload(text) : undefined;
    const message =
      typeof body === "object" && body !== null && "message" in body
        ? String((body as { message: unknown }).message)
        : `HTTP ${res.status}`;
    throw new ApiError(message, res.status, body);
  }
  return (text ? JSON.parse(text) : null) as T;
}

export async function listSeasons(): Promise<Season[]> {
  return getJson<Season[]>("/seasons/");
}

export type ListApplicationsParams = {
  season_id?: string;
  workflow_state?: string;
};

export async function listApplications(params?: ListApplicationsParams): Promise<ApplicationRead[]> {
  const sp = new URLSearchParams();
  if (params?.season_id) sp.set("season_id", params.season_id);
  if (params?.workflow_state) sp.set("workflow_state", params.workflow_state);
  const q = sp.toString();
  return getJson<ApplicationRead[]>(`/applications/${q ? `?${q}` : ""}`);
}

export async function getApplicationAggregate(applicationId: string): Promise<ApplicationAggregate> {
  return getJson<ApplicationAggregate>(`/applications/${applicationId}/aggregate`);
}

function queuePath(suffix: string, season_id?: string): string {
  const sp = new URLSearchParams();
  if (season_id) sp.set("season_id", season_id);
  const q = sp.toString();
  return `/applications/queues/${suffix}${q ? `?${q}` : ""}`;
}

export async function listReviewQueue(season_id?: string): Promise<ApplicationRead[]> {
  return getJson(queuePath("review", season_id));
}

export async function listAwaitingEnrollmentDecisionRun(season_id?: string): Promise<ApplicationRead[]> {
  return getJson(queuePath("awaiting-enrollment-decision-run", season_id));
}

export async function listAwaitingEnrollmentConfirmation(season_id?: string): Promise<ApplicationRead[]> {
  return getJson(queuePath("awaiting-enrollment-confirmation", season_id));
}

export async function listAwaitingCommitteeEnrollmentResolution(
  season_id?: string
): Promise<ApplicationRead[]> {
  return getJson(queuePath("awaiting-committee-enrollment-resolution", season_id));
}
