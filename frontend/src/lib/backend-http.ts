import { getApiBaseUrl } from "@/lib/api";

export type BackendErrorBody = {
  code?: string;
  message?: string;
  details?: unknown;
};

export function parseBackendErrorBody(text: string): BackendErrorBody | string {
  try {
    return JSON.parse(text) as BackendErrorBody;
  } catch {
    return text;
  }
}

export function messageFromBackendBody(body: BackendErrorBody | string | undefined): string {
  if (!body) return "Request failed";
  if (typeof body === "string") return body;
  if (body.message) return body.message;
  if (body.code) return body.code;
  return "Request failed";
}

export async function fetchBackend(path: string, init?: RequestInit): Promise<Response> {
  const base = getApiBaseUrl();
  const url = path.startsWith("http") ? path : `${base}${path.startsWith("/") ? path : `/${path}`}`;
  return fetch(url, { ...init, cache: "no-store" });
}

export async function postJson<T>(path: string, body: unknown): Promise<T> {
  const res = await fetchBackend(path, {
    method: "POST",
    headers: { "Content-Type": "application/json", Accept: "application/json" },
    body: JSON.stringify(body ?? {}),
  });
  const text = await res.text();
  if (!res.ok) {
    const parsed = text ? parseBackendErrorBody(text) : undefined;
    throw new Error(messageFromBackendBody(parsed));
  }
  return (text ? JSON.parse(text) : null) as T;
}
