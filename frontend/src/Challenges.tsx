import { useState } from "react";
import { CalendarDays, Camera } from "lucide-react";
import { Link, useParams } from "react-router-dom";
import {
  ApiError,
  submit,
  update,
  type Challenge,
  type Classroom,
  type Page,
  type Submission,
} from "./api";
import { useAuth } from "./Auth";
import {
  dateLabel,
  Empty,
  Form,
  Heading,
  input,
  Load,
  Pages,
  useResource,
} from "./ui";

export function Challenges() {
  const [page, setPage] = useState(1);
  const [cadence, setCadence] = useState("");
  const { user } = useAuth();
  const state = useResource<Page<Challenge>>(
    `challenges/?page=${page}&cadence=${cadence}`,
  );
  return (
    <>
      <Heading
        title="Environmental challenges"
        detail="Try an activity and submit evidence for review."
        action={
          user?.role !== "student" && (
            <Link className="button primary" to="/challenges/new">
              Create challenge
            </Link>
          )
        }
      />
      <label className="search-label">
        Frequency
        <select
          value={cadence}
          onChange={(event) => {
            setCadence(event.target.value);
            setPage(1);
          }}
        >
          <option value="">All challenges</option>
          <option value="once">One-time</option>
          <option value="daily">Daily</option>
          <option value="weekly">Weekly</option>
        </select>
      </label>
      <Load state={state}>
        {(data) => (
          <>
            <div className="card-grid">
              {data.results.map((challenge) => (
                <article className="card module-card" key={challenge.id}>
                  <div className="card-top">
                    <span className="icon-tile">
                      <CalendarDays size={21} />
                    </span>
                    <span className="tag">
                      {challenge.cadence === "once"
                        ? "One-time"
                        : challenge.cadence}
                    </span>
                  </div>
                  <h2>{challenge.title}</h2>
                  <p className="line-clamp-3">{challenge.instructions}</p>
                  <p className="muted">
                    {dateLabel(challenge.starts_on)} –{" "}
                    {dateLabel(challenge.ends_on)}
                  </p>
                  <Link
                    className="text-link"
                    to={`/challenges/${challenge.id}`}
                  >
                    View challenge
                  </Link>
                </article>
              ))}
            </div>
            {!data.results.length && (
              <Empty>No challenges are available for this filter.</Empty>
            )}
            <Pages page={data} value={page} change={setPage} />
          </>
        )}
      </Load>
    </>
  );
}

export function ChallengePage() {
  const { id } = useParams();
  const { user } = useAuth();
  const state = useResource<Challenge>(`challenges/${id}/`);
  return (
    <Load state={state}>
      {(challenge) => (
        <>
          <Link className="text-link" to="/challenges">
            ← Challenges
          </Link>
          <Heading
            title={challenge.title}
            detail={`${challenge.reward} XP on approval · ${dateLabel(challenge.starts_on)} – ${dateLabel(challenge.ends_on)}`}
          />
          <div className="detail-grid">
            <article className="card">
              <h2>Activity instructions</h2>
              <p className="whitespace-pre-wrap">{challenge.instructions}</p>
            </article>
            {user?.role === "student" ? (
              <article className="card">
                <h2 className="icon-heading">
                  <Camera size={20} /> Submit evidence
                </h2>
                <Form
                  label="Send for review"
                  action={async (data) => {
                    const file = data.get("evidence");
                    if (!(file instanceof File) || file.size > 3 * 1024 * 1024)
                      throw new ApiError(
                        400,
                        "Choose a JPEG or PNG under 3 MB.",
                      );
                    const submission = await submit<Submission>(
                      `challenges/${challenge.id}/submit/`,
                      data,
                    );
                    return `Submission status: ${submission.status}.`;
                  }}
                >
                  <label>
                    Evidence photo
                    <input
                      type="file"
                      name="evidence"
                      accept="image/jpeg,image/png"
                      required
                    />
                    <small>
                      JPEG or PNG, up to 3 MB. Keep names and faces out of the
                      photo.
                    </small>
                  </label>
                  <label>
                    Notes
                    <textarea name="notes" maxLength={1500} rows={3} />
                  </label>
                </Form>
                <Link className="text-link mt-5 inline-block" to="/submissions">
                  My submissions
                </Link>
              </article>
            ) : (
              <article className="card">
                <h2>Manage challenge</h2>
                <Link
                  className="text-link"
                  to={`/challenges/${challenge.id}/edit`}
                >
                  Edit challenge
                </Link>
              </article>
            )}
          </div>
        </>
      )}
    </Load>
  );
}

function ChallengeEditor({ challenge }: { challenge?: Challenge }) {
  const { user } = useAuth();
  const state = useResource<Page<Classroom>>("classrooms/?archived=false");
  return (
    <Load state={state}>
      {({ results }) => (
        <div className="card max-w-2xl">
          {user?.role === "teacher" && !results.length ? (
            <p>
              Create a{" "}
              <Link className="text-link" to="/classrooms">
                classroom
              </Link>{" "}
              before assigning a challenge.
            </p>
          ) : (
            <Form
              label={challenge ? "Save challenge" : "Publish challenge"}
              action={async (values) => {
                const room = input(values, "classroom");
                const body = {
                  title: input(values, "title"),
                  instructions: input(values, "instructions"),
                  reward: Number(values.get("reward")),
                  cadence: input(values, "cadence"),
                  classroom: room ? Number(room) : null,
                  starts_on: input(values, "starts_on"),
                  ends_on: input(values, "ends_on"),
                  published: values.has("published"),
                };
                if (challenge)
                  await update(`challenges/${challenge.id}/`, body);
                else await submit("challenges/", body);
                return challenge ? "Challenge updated." : "Challenge created.";
              }}
            >
              <label>
                Title
                <input
                  name="title"
                  defaultValue={challenge?.title}
                  maxLength={160}
                  required
                />
              </label>
              <label>
                Instructions
                <textarea
                  name="instructions"
                  defaultValue={challenge?.instructions}
                  rows={4}
                  maxLength={6000}
                  required
                />
              </label>
              <label>
                Classroom
                <select
                  name="classroom"
                  defaultValue={challenge?.classroom ?? ""}
                  required={user?.role === "teacher"}
                >
                  <option value="">
                    {user?.role === "administrator"
                      ? "All students"
                      : "Select a classroom"}
                  </option>
                  {results.map((room) => (
                    <option key={room.id} value={room.id}>
                      {room.name}
                    </option>
                  ))}
                </select>
              </label>
              <div className="form-row">
                <label>
                  Reward XP
                  <input
                    name="reward"
                    type="number"
                    min={1}
                    max={500}
                    defaultValue={challenge?.reward ?? 20}
                    required
                  />
                </label>
                <label>
                  Frequency
                  <select
                    name="cadence"
                    defaultValue={challenge?.cadence ?? "once"}
                  >
                    <option value="once">One-time</option>
                    <option value="daily">Daily</option>
                    <option value="weekly">Weekly</option>
                  </select>
                </label>
              </div>
              <div className="form-row">
                <label>
                  Start date
                  <input
                    name="starts_on"
                    type="date"
                    defaultValue={challenge?.starts_on}
                    required
                  />
                </label>
                <label>
                  End date
                  <input
                    name="ends_on"
                    type="date"
                    defaultValue={challenge?.ends_on}
                    required
                  />
                </label>
              </div>
              <label className="checkbox">
                <input
                  name="published"
                  type="checkbox"
                  defaultChecked={challenge?.published ?? true}
                />{" "}
                Published
              </label>
            </Form>
          )}
        </div>
      )}
    </Load>
  );
}

export function EditChallenge() {
  const { id } = useParams();
  const state = useResource<Challenge>(id ? `challenges/${id}/` : null);
  return (
    <>
      <Link className="text-link" to="/challenges">
        ← Challenges
      </Link>
      <Heading title={id ? "Edit challenge" : "Create a challenge"} />
      {id ? (
        <Load state={state}>
          {(challenge) => <ChallengeEditor challenge={challenge} />}
        </Load>
      ) : (
        <ChallengeEditor />
      )}
    </>
  );
}

export function Submissions() {
  const [page, setPage] = useState(1);
  const [status, setStatus] = useState("");
  const { user } = useAuth();
  const student = user?.role === "student";
  const state = useResource<Page<Submission>>(
    `submissions/?page=${page}&status=${status}`,
  );
  return (
    <>
      <Heading
        title={student ? "My submissions" : "Submission review"}
        detail={
          student
            ? "Track your reported and verified activities."
            : "Inspect evidence and document your decision."
        }
      />
      <label className="search-label">
        Status
        <select
          value={status}
          onChange={(event) => {
            setStatus(event.target.value);
            setPage(1);
          }}
        >
          <option value="">All</option>
          <option>pending</option>
          <option>approved</option>
          <option>rejected</option>
        </select>
      </label>
      <Load state={state}>
        {(data) => (
          <>
            {!data.results.length && (
              <Empty>No submissions match this filter.</Empty>
            )}
            <div className="stack">
              {data.results.map((row) => (
                <article className="card submission" key={row.id}>
                  <div className="card-top">
                    <h2>{row.challenge_title}</h2>
                    <span
                      className={`tag ${row.status === "approved" ? "success" : "warning"}`}
                    >
                      {row.status}
                    </span>
                  </div>
                  <p className="muted">
                    {student
                      ? dateLabel(row.submitted_at)
                      : `${row.student} · ${dateLabel(row.submitted_at)}`}
                  </p>
                  {row.notes && <p>{row.notes}</p>}
                  <a
                    className="text-link"
                    href={`/api/v1/submissions/${row.id}/evidence/`}
                    target="_blank"
                    rel="noopener noreferrer"
                  >
                    Open evidence photo
                  </a>
                  {row.review && (
                    <p className="mt-3">
                      {row.review.remarks ||
                        `Reviewed by ${row.review.reviewer}.`}
                    </p>
                  )}
                  {!student && row.status === "pending" && (
                    <Form
                      label="Record decision"
                      className="mt-4"
                      action={async (values) => {
                        await submit(`submissions/${row.id}/review/`, {
                          decision: input(values, "decision"),
                          remarks: input(values, "remarks"),
                        });
                        state.refresh();
                        return "Decision recorded.";
                      }}
                    >
                      <label>
                        Decision
                        <select name="decision">
                          <option value="approved">Approve</option>
                          <option value="rejected">Reject</option>
                        </select>
                      </label>
                      <label>
                        Review notes
                        <textarea name="remarks" maxLength={1000} rows={2} />
                      </label>
                    </Form>
                  )}
                </article>
              ))}
            </div>
            <Pages page={data} value={page} change={setPage} />
          </>
        )}
      </Load>
    </>
  );
}
