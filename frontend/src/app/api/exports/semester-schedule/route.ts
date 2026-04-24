import { getApiBaseUrl } from "@/lib/api";

export const dynamic = "force-dynamic";

export async function GET(req: Request): Promise<Response> {
  const url = new URL(req.url);
  const sp = url.searchParams;

  const base = getApiBaseUrl();
  const upstreamUrl = new URL(`${base}/applications/exports/semester-schedule`);
  const seasonId = sp.get("season_id");
  if (seasonId) upstreamUrl.searchParams.set("season_id", seasonId);

  const upstream = await fetch(upstreamUrl.toString(), { method: "GET", cache: "no-store" });

  // Pass through structured errors so the client can show friendly messages.
  if (!upstream.ok) {
    const text = await upstream.text();
    const ct = upstream.headers.get("Content-Type") ?? "text/plain; charset=utf-8";
    return new Response(text, { status: upstream.status, headers: { "Content-Type": ct } });
  }

  const buf = await upstream.arrayBuffer();
  const headers = new Headers();
  headers.set(
    "Content-Type",
    upstream.headers.get("Content-Type") ??
      "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
  );
  const cd = upstream.headers.get("Content-Disposition");
  if (cd) headers.set("Content-Disposition", cd);
  return new Response(buf, { status: 200, headers });
}

