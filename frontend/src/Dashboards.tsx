import { useState } from "react";
import { Award, BookOpen, CheckCircle2, Flame, Users, Zap } from "lucide-react";
import { Link, useParams } from "react-router-dom";
import {
  api,
  friendlyError,
  submit,
  update,
  type Badge,
  type Classroom,
  type Notification,
  type Overview,
  type Page,
  type Rank,
  type StudentDashboard,
  type StudentSummary,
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

function Stats({
  stats,
}: {
  stats: { label: string; value: number | string; icon: typeof Zap }[];
}) {
  return (
    <div className="stats">
      {stats.map(({ label, value, icon: Icon }) => (
        <article className="card stat" key={label}>
          <span className="icon-tile">
            <Icon size={20} />
          </span>
          <div>
            <p>{label}</p>
            <strong>{value}</strong>
          </div>
        </article>
      ))}
    </div>
  );
}

function ActivityOverview({
  overview,
  classroom = false,
}: {
  overview: Overview;
  classroom?: boolean;
}) {
  const { activities, points_by_day: days } = overview;
  const max = Math.max(1, ...days.map((day) => day.points));
  return (
    <div className="detail-grid">
      <section className="card">
        <h2>XP over time</h2>
        <p className="muted mb-4">
          Days with points earned in the past 30 days
        </p>
        {!days.length ? (
          <p>No points have been earned in this period.</p>
        ) : (
          <ul className="space-y-2" aria-label="Points by date">
            {days.map((day) => (
              <li key={day.date} className="chart-row">
                <span>{dateLabel(day.date)}</span>
                <meter
                  min={0}
                  max={max}
                  value={day.points}
                  aria-label={`XP on ${dateLabel(day.date)}`}
                />
                <strong>{day.points}</strong>
              </li>
            ))}
          </ul>
        )}
      </section>
      <section className="card">
        <h2>Activity and quiz summary</h2>
        <dl className="summary">
          {classroom && (
            <div>
              <dt>Assigned activity completion</dt>
              <dd>
                {overview.assigned_completion_rate === null
                  ? "—"
                  : `${overview.assigned_completion_rate}%`}
              </dd>
            </div>
          )}

          {!classroom && (
            <div>
              <dt>Legacy self-reports</dt>
              <dd>{activities.reported}</dd>
            </div>
          )}
          <div>
            <dt>Pending review</dt>
            <dd>{activities.pending}</dd>
          </div>
          <div>
            <dt>Verified activities</dt>
            <dd>{activities.verified}</dd>
          </div>
          <div>
            <dt>Rejected submissions</dt>
            <dd>{activities.rejected}</dd>
          </div>
          <div>
            <dt>Quiz attempts</dt>
            <dd>{overview.quizzes_attempted}</dd>
          </div>
          <div>
            <dt>Average quiz score</dt>
            <dd>
              {overview.average_quiz_score === null
                ? "—"
                : `${Math.round(overview.average_quiz_score)}%`}
            </dd>
          </div>
        </dl>
      </section>
    </div>
  );
}

function StudentHome() {
  const state = useResource<StudentDashboard>("analytics/student/");
  const { user } = useAuth();
  return (
    <>
      <Heading
        title={`Welcome, ${user?.first_name || user?.username}`}
        detail="Your learning, verified activities and earned experience."
        action={
          <Link className="button primary" to="/learn">
            Explore modules
          </Link>
        }
      />
      <Load state={state}>
        {(data) => (
          <>
            <Stats
              stats={[
                { label: "Experience points", value: data.points, icon: Zap },
                { label: "Level", value: data.level, icon: Award },
                { label: "Day streak", value: data.streak, icon: Flame },
                {
                  label: "Modules completed",
                  value: `${data.modules_completed} / ${data.modules_available}`,
                  icon: BookOpen,
                },
              ]}
            />
            <ActivityOverview overview={data} />
          </>
        )}
      </Load>
    </>
  );
}

function AdminHome() {
  const state = useResource<Overview>("analytics/platform/");
  return (
    <>
      <Heading
        title="Platform dashboard"
        detail="Review participation, manage content and moderate submissions."
        action={
          <a className="button primary" href="/admin/">
            Django admin
          </a>
        }
      />
      <Load state={state}>
        {(data) => (
          <>
            <Stats
              stats={[
                { label: "Active students", value: data.students, icon: Users },
                {
                  label: "Quiz attempts",
                  value: data.quizzes_attempted,
                  icon: BookOpen,
                },
                {
                  label: "Verified activities",
                  value: data.activities.verified,
                  icon: CheckCircle2,
                },
              ]}
            />
            <ActivityOverview overview={data} />
          </>
        )}
      </Load>
      <div className="card mt-5 flex flex-wrap gap-5">
        <Link className="text-link" to="/submissions">
          Moderate submissions
        </Link>
        <a className="text-link" href="/admin/auth/user/">
          Manage users and roles
        </a>
        <a className="text-link" href="/admin/challenges/review/">
          Review audit trail
        </a>
        <a className="text-link" href="/admin/learning/module/">
          Manage learning content
        </a>
      </div>
    </>
  );
}

export function Dashboard() {
  const { user } = useAuth();
  if (user?.role === "administrator") return <AdminHome />;
  if (user?.role === "teacher") return <Classrooms dashboard />;
  return <StudentHome />;
}

export function Classrooms({ dashboard = false }: { dashboard?: boolean }) {
  const [page, setPage] = useState(1);
  const { user } = useAuth();
  const educator = user?.role !== "student";
  const state = useResource<Page<Classroom>>(`classrooms/?page=${page}`);
  return (
    <>
      <Heading
        title={dashboard ? "Teacher dashboard" : "Classrooms"}
        detail={
          educator
            ? "Manage your classrooms, assignments and student activity."
            : "View your classroom memberships."
        }
        action={
          dashboard && (
            <Link className="button primary" to="/submissions">
              Review submissions
            </Link>
          )
        }
      />
      {educator && (
        <div className="card mb-5 max-w-md">
          <h2>Create a classroom</h2>
          <Form
            label="Create classroom"
            action={async (data) => {
              await submit("classrooms/", { name: input(data, "name") });
              state.refresh();
              return "Classroom created.";
            }}
          >
            <label>
              Classroom name
              <input name="name" maxLength={120} required />
            </label>
          </Form>
        </div>
      )}
      <Load state={state}>
        {(data) => (
          <>
            {!data.results.length && <Empty>You have no classrooms yet.</Empty>}
            <div className="card-grid">
              {data.results.map((room) => (
                <article className="card" key={room.id}>
                  <h2>{room.name}</h2>
                  <p className="muted">
                    {room.archived ? "Archived" : `Teacher: ${room.teacher}`}
                  </p>
                  {educator && (
                    <Link
                      className="text-link mt-3 inline-block"
                      to={`/classrooms/${room.id}`}
                    >
                      Manage classroom
                    </Link>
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

export function ClassroomPage() {
  const { id } = useParams();
  const [page, setPage] = useState(1);
  const [removeError, setRemoveError] = useState("");
  const room = useResource<Classroom>(`classrooms/${id}/`);
  const overview = useResource<Overview>(`analytics/classrooms/${id}/`);
  const students = useResource<Page<StudentSummary>>(
    `analytics/classrooms/${id}/students/?page=${page}`,
  );
  return (
    <Load state={room}>
      {(classroom) => (
        <>
          <Link className="text-link" to="/classrooms">
            ← Classrooms
          </Link>
          <Heading
            title={classroom.name}
            detail={
              classroom.archived
                ? "Archived classroom"
                : "Classroom progress and membership"
            }
          />
          <div className="detail-grid mb-5">
            <div className="card">
              <h2>Add a student</h2>
              <Form
                label="Add student"
                action={async (data) => {
                  await submit(`classrooms/${id}/members/`, {
                    username: input(data, "username"),
                  });
                  students.refresh();
                  overview.refresh();
                  return "Student enrolled.";
                }}
              >
                <label>
                  Student username
                  <input name="username" required />
                </label>
              </Form>
            </div>
            <div className="card">
              <h2>Classroom settings</h2>
              <Form
                label="Save classroom"
                action={async (data) => {
                  await update(`classrooms/${id}/`, {
                    name: input(data, "name"),
                    archived: data.has("archived"),
                  });
                  room.refresh();
                  return "Classroom updated.";
                }}
              >
                <label>
                  Name
                  <input
                    name="name"
                    defaultValue={classroom.name}
                    maxLength={120}
                    required
                  />
                </label>
                <label className="checkbox">
                  <input
                    name="archived"
                    type="checkbox"
                    defaultChecked={classroom.archived}
                  />{" "}
                  Archived
                </label>
              </Form>
            </div>
          </div>
          <Load state={overview}>
            {(data) => <ActivityOverview overview={data} classroom />}
          </Load>
          <section className="card mt-5">
            <h2>Student progress</h2>
            {removeError && (
              <p className="notice error" role="alert">
                {removeError}
              </p>
            )}
            <Load state={students}>
              {(data) =>
                !data.results.length ? (
                  <p>No active students in this classroom.</p>
                ) : (
                  <>
                    <div className="table-wrap">
                      <table>
                        <thead>
                          <tr>
                            <th>Student</th>
                            <th>Lessons read</th>
                            <th>Quizzes passed</th>
                            <th>Verified activities</th>
                            <th>XP</th>
                            <th>Membership</th>
                          </tr>
                        </thead>
                        <tbody>
                          {data.results.map((student) => (
                            <tr key={student.username}>
                              <th scope="row">{student.username}</th>
                              <td>{student.lessons_completed}</td>
                              <td>{student.quizzes_passed}</td>
                              <td>{student.verified_activities}</td>
                              <td>{student.points}</td>
                              <td>
                                <button
                                  className="text-link"
                                  onClick={async () => {
                                    setRemoveError("");
                                    try {
                                      await api(
                                        `classrooms/${id}/members/${student.membership_id}/`,
                                        { method: "DELETE" },
                                      );
                                      students.refresh();
                                      overview.refresh();
                                    } catch (error) {
                                      setRemoveError(friendlyError(error));
                                    }
                                  }}
                                >
                                  Remove {student.username}
                                </button>
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                    <Pages page={data} value={page} change={setPage} />
                  </>
                )
              }
            </Load>
          </section>
        </>
      )}
    </Load>
  );
}

export function Leaderboard() {
  const [page, setPage] = useState(1);
  const [room, setRoom] = useState("");
  const rooms = useResource<Page<Classroom>>("classrooms/?archived=false");
  const state = useResource<Page<Rank>>(
    `leaderboard/?page=${page}${room ? `&classroom=${room}` : ""}`,
  );
  return (
    <>
      <Heading
        title="Leaderboard"
        detail="Rankings reflect XP earned from assessed learning and verified activities. Global participation is opt-in."
      />
      <Load state={rooms}>
        {(data) => (
          <label className="search-label">
            Ranking
            <select
              value={room}
              onChange={(event) => {
                setRoom(event.target.value);
                setPage(1);
              }}
            >
              <option value="">Global</option>
              {data.results.map((room) => (
                <option key={room.id} value={room.id}>
                  {room.name}
                </option>
              ))}
            </select>
          </label>
        )}
      </Load>
      <Load state={state}>
        {(data) =>
          !data.results.length ? (
            <Empty>No eligible scores have been recorded.</Empty>
          ) : (
            <div className="card">
              <div className="table-wrap">
                <table>
                  <thead>
                    <tr>
                      <th>Rank</th>
                      <th>Student</th>
                      <th>Points</th>
                      <th>Level</th>
                    </tr>
                  </thead>
                  <tbody>
                    {data.results.map((row) => (
                      <tr key={row.username}>
                        <td>{row.rank}</td>
                        <th scope="row">{row.username}</th>
                        <td>{row.points}</td>
                        <td>{row.level}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <Pages page={data} value={page} change={setPage} />
            </div>
          )
        }
      </Load>
    </>
  );
}

export function Badges() {
  const state = useResource<Badge[]>("badges/");
  return (
    <>
      <Heading
        title="Achievements"
        detail="Badges unlock automatically as you earn experience."
      />
      <Load state={state}>
        {(data) =>
          !data.length ? (
            <Empty>No badges are available.</Empty>
          ) : (
            <div className="card-grid">
              {data.map((badge) => (
                <article className="card module-card" key={badge.code}>
                  <div className="card-top">
                    <span className="icon-tile">
                      <Award size={21} />
                    </span>
                    <span className={`tag ${badge.earned_at ? "success" : ""}`}>
                      {badge.earned_at ? "Earned" : "Locked"}
                    </span>
                  </div>
                  <h2>{badge.name}</h2>
                  <p>{badge.description}</p>
                  <p className="muted">
                    {badge.earned_at
                      ? dateLabel(badge.earned_at)
                      : `${badge.points_required} XP required`}
                  </p>
                </article>
              ))}
            </div>
          )
        }
      </Load>
    </>
  );
}

export function Notifications() {
  const [page, setPage] = useState(1);
  const state = useResource<Page<Notification>>(`notifications/?page=${page}`);
  return (
    <>
      <Heading title="Notifications" />
      <Load state={state}>
        {(data) => (
          <>
            {!data.results.length && <Empty>No notifications yet.</Empty>}
            <div className="stack">
              {data.results.map((row) => (
                <article key={row.id} className="card">
                  <h2>{row.challenge}</h2>
                  <p>Your submission was {row.decision}.</p>
                  {row.remarks && <p className="mt-2">{row.remarks}</p>}
                  {row.read_at ? (
                    <p className="muted mt-2">Read</p>
                  ) : (
                    <Form
                      label="Mark as read"
                      action={async () => {
                        await submit(`notifications/${row.id}/read/`);
                        state.refresh();
                      }}
                    >
                      {null}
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
