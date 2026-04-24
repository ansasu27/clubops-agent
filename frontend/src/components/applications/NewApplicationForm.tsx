"use client";

import { useRouter } from "next/navigation";
import { useState, useTransition } from "react";
import { createApplicationAction } from "@/app/(admin)/applications/new/actions";
import type { Season } from "@/lib/types";

const CLASS_DAYS = [
  "Monday",
  "Tuesday",
  "Wednesday",
  "Thursday",
  "Friday",
  "Saturday",
  "Sunday",
] as const;

type Props = {
  seasons: Season[];
};

export function NewApplicationForm({ seasons }: Props) {
  const router = useRouter();
  const [pending, startTransition] = useTransition();
  const [error, setError] = useState<string | null>(null);

  const [seasonId, setSeasonId] = useState(seasons[0]?.id ?? "");
  const [proposedClubName, setProposedClubName] = useState("");
  const [teacherName, setTeacherName] = useState("");
  const [teacherEmail, setTeacherEmail] = useState("");
  const [classDayOfWeek, setClassDayOfWeek] = useState<(typeof CLASS_DAYS)[number]>("Monday");
  const [classTimeText, setClassTimeText] = useState("");
  const [meetingScheduleNotes, setMeetingScheduleNotes] = useState("");
  const [roomLocation, setRoomLocation] = useState("");
  const [startDate, setStartDate] = useState("");
  const [endDate, setEndDate] = useState("");
  const [sessionCount, setSessionCount] = useState("12");
  const [courseOutline, setCourseOutline] = useState("");
  const [requiredMaterials, setRequiredMaterials] = useState("");

  function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    if (!seasonId) {
      setError("Select a season.");
      return;
    }
    if (startDate && endDate && startDate > endDate) {
      setError("Start date must be on or before end date.");
      return;
    }
    const sc = Number(sessionCount);
    if (!Number.isInteger(sc) || sc < 1) {
      setError("Session count must be a positive whole number.");
      return;
    }
    startTransition(async () => {
      const res = await createApplicationAction({
        season_id: seasonId,
        proposed_club_name: proposedClubName.trim(),
        teacher_name: teacherName.trim(),
        teacher_email: teacherEmail.trim(),
        meeting_schedule_text: meetingScheduleNotes.trim() || undefined,
        class_day_of_week: classDayOfWeek,
        class_time_text: classTimeText.trim(),
        room_or_location_text: roomLocation.trim(),
        start_date: startDate,
        end_date: endDate,
        session_count: sc,
        course_outline: courseOutline.trim(),
        required_materials: requiredMaterials.trim(),
      });
      if (!res.ok) {
        setError(res.message);
        return;
      }
      router.push(`/applications/${res.id}`);
      router.refresh();
    });
  }

  if (seasons.length === 0) {
    return (
      <div className="rounded-lg border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-950">
        No seasons found. Create a season first (e.g. <code className="rounded bg-white/80 px-1">POST /api/v1/seasons/</code>
        ), then reload this page.
      </div>
    );
  }

  return (
    <form onSubmit={onSubmit} className="max-w-2xl space-y-5">
      {error ? (
        <div className="rounded-md border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-900">{error}</div>
      ) : null}

      <div>
        <label htmlFor="season_id" className="block text-xs font-medium uppercase tracking-wide text-neutral-600">
          Season
        </label>
        <select
          id="season_id"
          required
          className="mt-1 w-full rounded-md border border-neutral-300 px-3 py-2 text-sm shadow-sm"
          value={seasonId}
          onChange={(e) => setSeasonId(e.target.value)}
        >
          {seasons.map((s) => (
            <option key={s.id} value={s.id}>
              {s.label}
            </option>
          ))}
        </select>
      </div>

      <div>
        <label htmlFor="proposed_club_name" className="block text-xs font-medium uppercase tracking-wide text-neutral-600">
          Proposed club name
        </label>
        <input
          id="proposed_club_name"
          required
          minLength={1}
          maxLength={500}
          className="mt-1 w-full rounded-md border border-neutral-300 px-3 py-2 text-sm shadow-sm"
          value={proposedClubName}
          onChange={(e) => setProposedClubName(e.target.value)}
        />
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        <div>
          <label htmlFor="teacher_name" className="block text-xs font-medium uppercase tracking-wide text-neutral-600">
            Teacher name
          </label>
          <input
            id="teacher_name"
            required
            minLength={1}
            maxLength={200}
            className="mt-1 w-full rounded-md border border-neutral-300 px-3 py-2 text-sm shadow-sm"
            value={teacherName}
            onChange={(e) => setTeacherName(e.target.value)}
          />
        </div>
        <div>
          <label htmlFor="teacher_email" className="block text-xs font-medium uppercase tracking-wide text-neutral-600">
            Teacher email
          </label>
          <input
            id="teacher_email"
            type="email"
            required
            className="mt-1 w-full rounded-md border border-neutral-300 px-3 py-2 text-sm shadow-sm"
            value={teacherEmail}
            onChange={(e) => setTeacherEmail(e.target.value)}
          />
        </div>
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        <div>
          <label htmlFor="class_day" className="block text-xs font-medium uppercase tracking-wide text-neutral-600">
            Class day (weekly)
          </label>
          <select
            id="class_day"
            required
            className="mt-1 w-full rounded-md border border-neutral-300 px-3 py-2 text-sm shadow-sm"
            value={classDayOfWeek}
            onChange={(e) => setClassDayOfWeek(e.target.value as (typeof CLASS_DAYS)[number])}
          >
            {CLASS_DAYS.map((d) => (
              <option key={d} value={d}>
                {d}
              </option>
            ))}
          </select>
        </div>
        <div>
          <label htmlFor="class_time" className="block text-xs font-medium uppercase tracking-wide text-neutral-600">
            Class time
          </label>
          <input
            id="class_time"
            required
            minLength={1}
            maxLength={2000}
            placeholder="e.g. 3:30–4:45pm"
            className="mt-1 w-full rounded-md border border-neutral-300 px-3 py-2 text-sm shadow-sm"
            value={classTimeText}
            onChange={(e) => setClassTimeText(e.target.value)}
          />
        </div>
      </div>

      <div>
        <label htmlFor="meeting_schedule_notes" className="block text-xs font-medium uppercase tracking-wide text-neutral-600">
          Extra schedule notes <span className="font-normal text-neutral-500">(optional)</span>
        </label>
        <textarea
          id="meeting_schedule_notes"
          maxLength={5000}
          rows={2}
          className="mt-1 w-full rounded-md border border-neutral-300 px-3 py-2 text-sm shadow-sm"
          value={meetingScheduleNotes}
          onChange={(e) => setMeetingScheduleNotes(e.target.value)}
          placeholder="Optional context (exceptions, holidays, etc.)"
        />
      </div>

      <div>
        <label htmlFor="room_location" className="block text-xs font-medium uppercase tracking-wide text-neutral-600">
          Room / location
        </label>
        <textarea
          id="room_location"
          required
          minLength={1}
          maxLength={2000}
          rows={2}
          className="mt-1 w-full rounded-md border border-neutral-300 px-3 py-2 text-sm shadow-sm"
          value={roomLocation}
          onChange={(e) => setRoomLocation(e.target.value)}
        />
      </div>

      <div className="grid gap-4 sm:grid-cols-2">
        <div>
          <label htmlFor="start_date" className="block text-xs font-medium uppercase tracking-wide text-neutral-600">
            Start date
          </label>
          <input
            id="start_date"
            type="date"
            required
            className="mt-1 w-full rounded-md border border-neutral-300 px-3 py-2 text-sm shadow-sm"
            value={startDate}
            onChange={(e) => setStartDate(e.target.value)}
          />
        </div>
        <div>
          <label htmlFor="end_date" className="block text-xs font-medium uppercase tracking-wide text-neutral-600">
            End date
          </label>
          <input
            id="end_date"
            type="date"
            required
            className="mt-1 w-full rounded-md border border-neutral-300 px-3 py-2 text-sm shadow-sm"
            value={endDate}
            onChange={(e) => setEndDate(e.target.value)}
          />
        </div>
      </div>

      <div>
        <label htmlFor="session_count" className="block text-xs font-medium uppercase tracking-wide text-neutral-600">
          Session count (for cost planning)
        </label>
        <input
          id="session_count"
          type="number"
          required
          min={1}
          step={1}
          className="mt-1 w-full rounded-md border border-neutral-300 px-3 py-2 text-sm shadow-sm"
          value={sessionCount}
          onChange={(e) => setSessionCount(e.target.value)}
        />
      </div>

      <div>
        <label htmlFor="course_outline" className="block text-xs font-medium uppercase tracking-wide text-neutral-600">
          Course outline
        </label>
        <textarea
          id="course_outline"
          required
          minLength={1}
          maxLength={50000}
          rows={5}
          className="mt-1 w-full rounded-md border border-neutral-300 px-3 py-2 text-sm shadow-sm"
          value={courseOutline}
          onChange={(e) => setCourseOutline(e.target.value)}
        />
      </div>

      <div>
        <label htmlFor="required_materials" className="block text-xs font-medium uppercase tracking-wide text-neutral-600">
          Required materials
        </label>
        <textarea
          id="required_materials"
          required
          minLength={1}
          maxLength={50000}
          rows={3}
          className="mt-1 w-full rounded-md border border-neutral-300 px-3 py-2 text-sm shadow-sm"
          value={requiredMaterials}
          onChange={(e) => setRequiredMaterials(e.target.value)}
        />
      </div>

      <div className="flex flex-wrap gap-3 pt-2">
        <button
          type="submit"
          disabled={pending}
          className="rounded-md bg-neutral-900 px-4 py-2 text-sm font-medium text-white hover:bg-neutral-800 disabled:opacity-50"
        >
          {pending ? "Creating…" : "Create draft application"}
        </button>
      </div>
    </form>
  );
}
