# ClubOps Agent — Admin frontend

Next.js (App Router) + TypeScript + Tailwind admin UI for the ClubOps backend.

## Prerequisites

- Backend running per `backend/README.md` (e.g. `uvicorn app.main:app --reload --port 8000`).
- From repo root: Postgres + `alembic upgrade head` if you need real data.

## Configure API URL

```bash
cd frontend
cp .env.example .env.local
```

Edit `.env.local` if the API is not at `http://127.0.0.1:8000/api/v1`.

Use **`CLUBOPS_API_BASE_URL`** for all server-side calls (initial page data, **Next.js server actions** that proxy workflow commands to FastAPI). The browser does not need to reach the API directly for Stage B/C as implemented.

## Run

```bash
cd frontend
npm install
npm run dev
```

Open [http://127.0.0.1:3000](http://127.0.0.1:3000) — root redirects to `/dashboard`.

## Implemented scope

### Stage B

- Admin shell, **Dashboard**, **Applications** list (season + workflow filters).
- Shared **`src/lib/api.ts`**, **`src/lib/types.ts`**, **`src/lib/utils.ts`**, **`src/lib/dashboard-utils.ts`**.
- **`WorkflowStateBadge`**, **`PendingActionCard`**, **`ApplicationsTable`**, **`ApplicationsFilters`**.

### Stage C

- **`/applications/new`** — create form (`POST /applications/`), seasons from API, redirect to detail on success.
- **`/applications/[id]`** full detail: section-based layout (overview, documents, intake, review, enrollment, generated docs + publish status, timeline).
- **Single aggregate fetch** on the server per navigation; after mutations, **`revalidatePath`** + **`router.refresh()`** reload aggregate.
- **Workflow control** sidebar with grouped actions + **confirmation modal** (human acknowledgement where the API requires it).
- **Document upload** (multipart) via server action.
- Shallow **action hints** in `src/lib/workflow-actions-ui.ts` — backend remains source of truth for legal transitions.

## CORS

Server Components and server actions call the API from the Next server, so **CORS is not required** for this MVP.
