# ClubOps Agent — backend (MVP)

## Design notes (Slice 1)

- **Required application fields (MVP):** `season_id`, `proposed_club_name`, `teacher_name`, `teacher_email`, `meeting_schedule_text`, `room_or_location_text`, `start_date`, `end_date`, `fee_amount` (positive integer), `target_size` (positive integer). **Required documents:** `SYLLABUS_PDF`, `SAFETY_PLAN_PDF` (see `app.core.enums`).
- **Fees:** `fee_amount` is a positive integer (school admin demo; not minor units).
- **History vs dashboard columns:** Append-only tables (`intake_runs`, `review_summaries`, `enrollment_decisions`, `workflow_events`, and versioned `generated_documents`) are the **source of truth** for history. Denormalized fields on `club_applications` (`latest_intake_is_complete`, `latest_enrollment_recommendation`, `latest_review_summary_version`) hold the **latest snapshot** for fast list/dashboard queries only; they must be updated whenever a new append-only row is written.
- **Enrollment action name:** The human step that accepts the deterministic recommendation and advances workflow is modeled as `CONFIRM_ENROLLMENT_RECOMMENDATION` (see Slice 4 routes).
- **DECISION_CONFIRMED vs outcome:** `workflow_state == DECISION_CONFIRMED` means a human confirmed the enrollment phase at the workflow level. The **actual** go/cancel outcome is always `enrollment_decision_resolved` (`OPEN` or `CANCEL`) — never infer offering status from the workflow label alone.
- **Enrollment decision reruns:** While still in `ENROLLMENT_CLOSED`, `run-enrollment-decision` may be called repeatedly. Each call **appends** a row to `enrollment_decisions` and refreshes `latest_enrollment_recommendation` to the newest evaluation. `confirm-enrollment-recommendation` requires **both** a non-null snapshot **and** at least one persisted `enrollment_decisions` row.
- **REJECTED vs CANCELLED:** `REJECTED` = proposal failed **committee review** (review phase). `CANCELLED` = **operational** terminal state after enrollment when the human-confirmed resolution was **cancel** and the **publish-announcement** flow has completed (see Slice 5). It is not a review rejection.

## Transactions / sessions (important)

- `get_db()` **only yields** a SQLAlchemy `Session` and **closes** it at the end of the request. It does **not** auto-commit.
- **Command-style** service/workflow functions own transaction boundaries using `with session.begin(): ...` so multi-step workflows are explicit and atomic (submit/intake, uploads, committee actions, etc.).
- `SessionLocal` sets `expire_on_commit=False` so returning ORM rows to Pydantic response models after an explicit commit remains ergonomic.

### Nesting guideline (going forward)

- **Orchestration / workflow command modules** (e.g. `workflow_enrollment_service.py`) should own `with session.begin():` for the commands they expose.
- Avoid calling those workflow commands from *inside* another `session.begin()` block unless you intentionally use savepoints (`begin_nested()`).
- **Slice 4 enrollment** commands are centralized in `workflow_enrollment_service.py` so they stay atomic without nesting into other workflow transactions.

## Run (local)

1. Start Postgres: from repo root, `docker compose up -d postgres`
2. `cd backend && python -m venv .venv && source .venv/bin/activate` (Windows: `.venv\Scripts\activate`)
3. `pip install -e .` (installs all `pyproject.toml` dependencies, including **openpyxl** for semester schedule Excel export)
4. `cp .env.example .env` and adjust if needed
5. `alembic upgrade head`
6. `uvicorn app.main:app --reload --port 8000`

Health check: `GET http://127.0.0.1:8000/api/v1/health`

If API calls return **`503` + `DATABASE_SCHEMA_MISMATCH`**, the Postgres database has not applied newer migrations (common after pulling code). Run **`alembic upgrade head`** again from `backend/`.

## Slice 2 — applications + intake

### Document replace semantics

Upload endpoint: `POST /api/v1/applications/{id}/documents` (`multipart/form-data` with `doc_type` + `file`).

- DB enforces one row per `(application_id, doc_type)` for uploads (`SYLLABUS_PDF`, `SAFETY_PLAN_PDF`).
- Uploading again for the same `doc_type` **updates the existing row** and **deletes the previous file** from `upload_dir`. Prior file bytes are **not** retained (not append-only).
- **MVP tradeoff:** a new object file is written during the DB transaction; if the transaction fails after the write, the new bytes may remain on disk as an **orphan** (no DB reference). If the process crashes after commit but before deleting the old object, the old file may become an orphan. Production systems typically add a sweeper or transactional outbox.

### Core endpoints

- `POST /api/v1/seasons/`
- `GET /api/v1/seasons/`
- `POST /api/v1/applications/`
- `GET /api/v1/applications/?season_id=<uuid>`
- `GET /api/v1/applications/{id}`
- `GET /api/v1/applications/{id}/aggregate`
- `PATCH /api/v1/applications/{id}`
- `POST /api/v1/applications/{id}/documents`
- `POST /api/v1/applications/{id}/actions/submit`
- `GET /api/v1/applications/?workflow_state=READY_FOR_REVIEW` (optional `season_id`)
- `GET /api/v1/applications/queues/review` (alias queue for `READY_FOR_REVIEW`)
- `POST /api/v1/applications/{id}/actions/committee-confirm`
- `POST /api/v1/applications/{id}/actions/authorize-enrollment`

## Slice 4 — enrollment operations + decision agent

### State meanings (review vs enrollment)

- **`REVIEW_COMPLETED`**: committee approved the proposal; **not** yet authorized to run enrollment.
- **`APPROVED_FOR_ENROLLMENT`**: admin authorized enrollment to begin (`authorize-enrollment`).

### New endpoints

- `POST /api/v1/applications/{id}/actions/open-enrollment` (body: `OpenEnrollmentBody` with human confirmation)
- `POST /api/v1/applications/{id}/actions/close-enrollment` (`CloseEnrollmentBody`)
- `POST /api/v1/applications/{id}/actions/set-enrollment-count` (`SetEnrollmentCountBody`)
- `POST /api/v1/applications/{id}/actions/run-enrollment-decision` (optional `{ "actor": "..." }`) — **persists** `enrollment_decisions` + updates `latest_enrollment_recommendation` **without** changing `workflow_state`
- `POST /api/v1/applications/{id}/actions/confirm-enrollment-recommendation` (`ConfirmEnrollmentRecommendationBody`) — human confirmation; routes to `DECISION_CONFIRMED` or `PENDING_COMMITTEE_DECISION`
- `POST /api/v1/applications/{id}/actions/resolve-committee-enrollment` (`ResolveCommitteeEnrollmentBody`)

### Queues

- `GET /api/v1/applications/queues/awaiting-enrollment-decision-run` — `ENROLLMENT_CLOSED` and no snapshot yet (`latest_enrollment_recommendation` is null)
- `GET /api/v1/applications/queues/awaiting-enrollment-confirmation` — `ENROLLMENT_CLOSED` and snapshot present (needs human confirm)
- `GET /api/v1/applications/queues/awaiting-committee-enrollment-resolution` — `PENDING_COMMITTEE_DECISION`

### Aggregate payload

- `GET .../aggregate` now also returns `latest_enrollment_decision` (latest append-only row parsed).

### Quick manual test (curl)

Create a tiny valid PDF for upload tests:

```bash
printf '%s' '%PDF-1.4\n1 0 obj<<>>endobj\ntrailer<<>>\n%%EOF\n' > /tmp/syllabus.pdf
```

Create season + application, upload both required docs, submit:

```bash
BASE=http://127.0.0.1:8000/api/v1
SEASON=$(curl -sS -X POST "$BASE/seasons/" -H 'content-type: application/json' -d '{"label":"2026 Fall"}' | python -c 'import sys, json; print(json.load(sys.stdin)["id"])')
APP=$(curl -sS -X POST "$BASE/applications/" -H 'content-type: application/json' -d "{\"season_id\":\"$SEASON\",\"proposed_club_name\":\"Robotics Club\",\"teacher_name\":\"Jane Doe\",\"teacher_email\":\"jane@school.edu\",\"meeting_schedule_text\":\"Tue 3:30pm\",\"room_or_location_text\":\"Lab 204\",\"start_date\":\"2026-09-01\",\"end_date\":\"2026-12-15\",\"fee_amount\":50,\"target_size\":24}" | python -c 'import sys, json; print(json.load(sys.stdin)["id"])')

curl -sS -X POST "$BASE/applications/$APP/documents" -F doc_type=SYLLABUS_PDF -F file=@/tmp/syllabus.pdf
curl -sS -X POST "$BASE/applications/$APP/documents" -F doc_type=SAFETY_PLAN_PDF -F file=@/tmp/syllabus.pdf

curl -sS -X POST "$BASE/applications/$APP/actions/submit" -H 'content-type: application/json' -d '{"actor":"Admin"}'
curl -sS "$BASE/applications/$APP/aggregate"
```

Re-upload the same `doc_type` to verify replace (same document row id should remain stable; `uploaded_at` changes).

## Slice 5 — document agent (deterministic) + publish

### Template / rendering layout

- **Context builder:** `app/services/documents/context.py` — loads `ClubApplication` (+ `Season`, optional latest `ReviewSummary`) into a flat `dict` for templates.
- **Renderer:** `app/services/documents/renderer.py` — Jinja2 `Environment` with `StrictUndefined`, templates under `app/services/documents/templates/*.md.j2`.
- **Optional polish hook:** `app/services/documents/polish.py` — `maybe_polish_markdown` is a **no-op** today; workflow never depends on it.
- **Document agent (pure):** `app/services/documents/document_agent.py` — maps each `DocType` slice (`BROCHURE`, `ANNOUNCEMENT`, `TEACHER_STATUS_EMAIL`) to rendered markdown drafts. **No DB writes.**
- **Workflow commands:** `app/services/workflow_documents_service.py` — `generate_documents` (append-only `generated_documents` + `GENERATE_DOCUMENTS` event) and `publish_announcement` (state transition + `PUBLISH_ANNOUNCEMENT` event). Generation and publish transitions stay in **separate** functions; routes stay thin.

### Versioning

- Table `generated_documents` is **append-only**: each `POST .../actions/generate-documents` inserts **three** new rows (one per generated type) with `version` incremented per `(application_id, doc_type)`.

### New endpoints

- `POST /api/v1/applications/{id}/actions/generate-documents` — body `GenerateDocumentsBody` (`confirmation`, optional `polish_with_llm`). Allowed in **`DECISION_CONFIRMED`** or **`ANNOUNCED`**.
- `POST /api/v1/applications/{id}/actions/publish-announcement` — body `PublishAnnouncementBody` (`confirmation`). Allowed only from **`DECISION_CONFIRMED`**.

### Publish semantics (explicit)

After human confirmation on publish:

- If `enrollment_decision_resolved == OPEN` → `workflow_state` becomes **`ANNOUNCED`** (offering publicized).
- If `enrollment_decision_resolved == CANCEL` → `workflow_state` becomes **`CANCELLED`** (operational terminal). We **do not** move cancel outcomes to `ANNOUNCED`; the announcement here is the **cancellation notice**, not a “go live” offering.

`announcement_published_at` / `announcement_published_by` are set in **both** branches.

### Aggregate payload

- `GET .../aggregate` includes `latest_generated_documents`: a map of `DocType` → latest row (or `null` per type if never generated).

### Example payloads

**Generate documents**

Request:

```json
{
  "polish_with_llm": false,
  "confirmation": { "acknowledged": true, "acknowledged_by": "admin@school.edu" }
}
```

Response (`GeneratedDocumentsBundleResult`): `application` (full `ApplicationRead`) plus `created_document_ids`, e.g.

```json
{
  "application": { "...": "..." },
  "created_document_ids": {
    "BROCHURE": "8f2c…",
    "ANNOUNCEMENT": "a91b…",
    "TEACHER_STATUS_EMAIL": "44ee…"
  }
}
```

**Publish announcement**

Request:

```json
{
  "confirmation": { "acknowledged": true, "acknowledged_by": "admin@school.edu" }
}
```

Response: `ApplicationRead` with updated `workflow_state` (`ANNOUNCED` or `CANCELLED`), `announcement_published_at`, and `announcement_published_by`.
