export type Role = "student" | "teacher" | "administrator";
export type User = {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  role: Role;
  show_on_leaderboard: boolean;
};
export type Page<T> = {
  count: number;
  next: string | null;
  previous: string | null;
  results: T[];
};
export type Progress = {
  done: number;
  total: number;
  percent: number;
  complete: boolean;
};
export type Module = {
  id: number;
  title: string;
  summary: string;
  difficulty: string;
  objectives: string;
  progress: Progress;
};
export type ModuleDetail = Module & {
  lessons: { id: number; title: string; body: string; completed: boolean }[];
  quizzes: { id: number; title: string }[];
};
export type Quiz = {
  id: number;
  title: string;
  module_id: number;
  pass_percent: number;
  questions: {
    id: number;
    prompt: string;
    choices: { id: number; text: string }[];
  }[];
};
export type Attempt = {
  id: number;
  correct_count: number;
  question_count: number;
  score_percent: number;
  passed: boolean;
  answers: {
    question: number;
    choice: number;
    correct: boolean;
    explanation: string;
  }[];
};
export type Classroom = {
  id: number;
  name: string;
  teacher: string;
  archived: boolean;
};
export type Challenge = {
  id: number;
  title: string;
  instructions: string;
  classroom: number | null;
  cadence: "once" | "daily" | "weekly";
  reward: number;
  starts_on: string;
  ends_on: string;
  published: boolean;
};
export type Submission = {
  id: number;
  challenge: number;
  challenge_title: string;
  student: string;
  notes: string;
  status: "pending" | "approved" | "rejected";
  reward: number;
  period_start: string;
  submitted_at: string;
  review: { reviewer: string; remarks: string; reviewed_at: string } | null;
};
export type Notification = {
  id: number;
  challenge: string;
  decision: string;
  remarks: string;
  read_at: string | null;
};
export type Badge = {
  code: string;
  name: string;
  description: string;
  points_required: number;
  earned_at: string | null;
};
export type Rank = {
  rank: number;
  username: string;
  points: number;
  level: number;
};
export type StudentSummary = {
  membership_id: number;
  username: string;
  lessons_completed: number;
  quizzes_passed: number;
  verified_activities: number;
  points: number;
};
export type Overview = {
  assigned_completion_rate: number | null;
  students: number;
  quizzes_attempted: number;
  average_quiz_score: number | null;
  activities: {
    reported: number;
    pending: number;
    verified: number;
    rejected: number;
  };
  points_by_day: { date: string; points: number }[];
};
export type StudentDashboard = Overview & {
  points: number;
  level: number;
  streak: number;
  modules_available: number;
  modules_completed: number;
};

export class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}

function messages(value: unknown, prefix = ""): string[] {
  if (typeof value === "string")
    return [prefix ? `${prefix}: ${value}` : value];
  if (Array.isArray(value))
    return value.flatMap((item) => messages(item, prefix));
  if (value && typeof value === "object") {
    return Object.entries(value).flatMap(([key, item]) =>
      messages(
        item,
        ["detail", "non_field_errors"].includes(key)
          ? prefix
          : key.replaceAll("_", " "),
      ),
    );
  }
  return [];
}

export async function api<T>(
  path: string,
  options: { method?: string; body?: unknown; signal?: AbortSignal } = {},
): Promise<T> {
  const { method = "GET", body, signal } = options;
  const headers = new Headers({ Accept: "application/json" });
  if (!["GET", "HEAD"].includes(method)) {
    const cookie = document.cookie
      .split("; ")
      .find((part) => part.startsWith("csrftoken="));
    const token = cookie
      ? decodeURIComponent(cookie.slice("csrftoken=".length))
      : (await api<{ csrfToken: string }>("auth/csrf/", { signal })).csrfToken;
    headers.set("X-CSRFToken", token);
  }
  const multipart = body instanceof FormData;
  if (body !== undefined && !multipart)
    headers.set("Content-Type", "application/json");
  const response = await fetch(`/api/v1/${path}`, {
    method,
    headers,
    credentials: "same-origin",
    body: multipart
      ? body
      : body === undefined
        ? undefined
        : JSON.stringify(body),
    signal,
  });
  if (response.status === 204) return undefined as T;
  const data = await response.json().catch(() => null);
  if (!response.ok) {
    const detail = messages(data?.error?.details ?? data?.detail);
    throw new ApiError(
      response.status,
      detail.join(" ") || "The request could not be completed.",
    );
  }
  return data as T;
}

export const submit = <T>(path: string, body?: unknown) =>
  api<T>(path, { method: "POST", body });
export const update = <T>(path: string, body: unknown) =>
  api<T>(path, { method: "PATCH", body });
export const friendlyError = (error: unknown) =>
  error instanceof ApiError
    ? error.message
    : "Could not connect. Please try again.";
