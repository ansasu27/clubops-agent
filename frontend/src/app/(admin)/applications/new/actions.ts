"use server";

import { revalidatePath } from "next/cache";

import { postJson } from "@/lib/backend-http";
import type { ApplicationRead } from "@/lib/types";

/** Mirrors backend `ApplicationCreate` (POST /applications/). */
export type CreateApplicationPayload = {
  season_id: string;
  proposed_club_name: string;
  teacher_name: string;
  teacher_email: string;
  meeting_schedule_text?: string;
  class_day_of_week: string;
  class_time_text: string;
  room_or_location_text: string;
  start_date: string;
  end_date: string;
  session_count: number;
  course_outline: string;
  required_materials: string;
};

export async function createApplicationAction(
  payload: CreateApplicationPayload
): Promise<{ ok: true; id: string } | { ok: false; message: string }> {
  try {
    const body: Record<string, unknown> = {
      season_id: payload.season_id,
      proposed_club_name: payload.proposed_club_name,
      teacher_name: payload.teacher_name,
      teacher_email: payload.teacher_email,
      class_day_of_week: payload.class_day_of_week,
      class_time_text: payload.class_time_text,
      room_or_location_text: payload.room_or_location_text,
      start_date: payload.start_date,
      end_date: payload.end_date,
      session_count: Number(payload.session_count),
      course_outline: payload.course_outline,
      required_materials: payload.required_materials,
    };
    const ms = payload.meeting_schedule_text?.trim();
    if (ms) {
      body.meeting_schedule_text = ms;
    }
    const app = await postJson<ApplicationRead>("/applications/", body);
    revalidatePath("/applications");
    revalidatePath("/dashboard");
    return { ok: true, id: app.id };
  } catch (e) {
    return { ok: false, message: e instanceof Error ? e.message : "Create failed" };
  }
}
