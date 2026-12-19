import { useState } from "react";
import { ArrowRight, BookOpen, Check, Leaf } from "lucide-react";
import { Link, useParams } from "react-router-dom";
import {
  submit,
  type Attempt,
  type Classroom,
  type Module,
  type ModuleDetail,
  type Page,
  type Quiz,
} from "./api";
import { useAuth } from "./Auth";
import { Empty, Form, Heading, Load, Pages, useResource } from "./ui";

export function Modules() {
  const [page, setPage] = useState(1);
  const [search, setSearch] = useState("");
  const state = useResource<Page<Module>>(
    `modules/?page=${page}&search=${encodeURIComponent(search)}`,
  );
  return (
    <>
      <Heading
        title="Learning library"
        detail="Read a lesson, check your understanding, and track your progress."
      />
      <label className="search-label">
        Search modules
        <input
          type="search"
          value={search}
          onChange={(event) => {
            setSearch(event.target.value);
            setPage(1);
          }}
        />
      </label>
      <Load state={state}>
        {(data) => (
          <>
            {!data.results.length && (
              <Empty>No modules match your search.</Empty>
            )}
            <div className="card-grid">
              {data.results.map((module) => (
                <article key={module.id} className="card module-card">
                  <div className="card-top">
                    <span className="icon-tile">
                      <Leaf size={21} />
                    </span>
                    <span className="tag">{module.difficulty}</span>
                  </div>
                  <h2>{module.title}</h2>
                  <p>{module.summary}</p>
                  <div className="progress-label">
                    <span>
                      {module.progress.complete ? "Completed" : "Progress"}
                    </span>
                    <strong>{module.progress.percent}%</strong>
                  </div>
                  <progress
                    value={module.progress.percent}
                    max={100}
                    aria-label={`${module.title} progress`}
                  />
                  <Link
                    className="text-link inline-flex gap-2 items-center"
                    to={`/learn/${module.id}`}
                  >
                    Open module <ArrowRight size={16} />
                  </Link>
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

function AssignModule({ module }: { module: number }) {
  const rooms = useResource<Page<Classroom>>("classrooms/?archived=false");
  return (
    <Load state={rooms}>
      {(data) =>
        data.results.length > 0 && (
          <div className="card">
            <h2>Assign to a classroom</h2>
            <Form
              label="Assign module"
              action={async (values) => {
                await submit(`modules/${module}/assign/`, {
                  classroom: Number(values.get("classroom")),
                });
                return "Module assigned.";
              }}
            >
              <label>
                Classroom
                <select name="classroom" required>
                  {data.results.map((room) => (
                    <option value={room.id} key={room.id}>
                      {room.name}
                    </option>
                  ))}
                </select>
              </label>
            </Form>
          </div>
        )
      }
    </Load>
  );
}

export function ModulePage() {
  const { id } = useParams();
  const { user } = useAuth();
  const state = useResource<ModuleDetail>(`modules/${id}/`);
  return (
    <Load state={state}>
      {(module) => (
        <>
          <Link className="text-link" to="/learn">
            ← Learning library
          </Link>
          <Heading title={module.title} detail={module.summary} />
          <div className="detail-grid">
            <section className="stack" aria-label="Lessons">
              {module.lessons.map((lesson) => (
                <article className="card lesson" key={lesson.id}>
                  <h2>
                    <BookOpen size={19} /> {lesson.title}
                  </h2>
                  {lesson.body.split("\n\n").map((paragraph, index) => (
                    <p key={index}>{paragraph}</p>
                  ))}
                  {lesson.completed ? (
                    <span className="tag success">
                      <Check size={15} /> Completed
                    </span>
                  ) : (
                    user?.role === "student" && (
                      <Form
                        label="Mark lesson complete"
                        action={async () => {
                          await submit(`lessons/${lesson.id}/complete/`);
                          state.refresh();
                          return "Lesson recorded.";
                        }}
                      >
                        <span />
                      </Form>
                    )
                  )}
                </article>
              ))}
              {!module.lessons.length && (
                <Empty>No lessons have been published.</Empty>
              )}
            </section>
            <aside className="stack">
              <div className="card">
                <h2>Learning objectives</h2>
                <ul className="list-disc pl-5 space-y-2">
                  {module.objectives
                    .split("\n")
                    .filter(Boolean)
                    .map((objective) => (
                      <li key={objective}>{objective}</li>
                    ))}
                </ul>
              </div>
              <div className="card">
                <h2>Module progress</h2>
                <p>
                  {module.progress.done} of {module.progress.total} activities
                  completed
                </p>
                <progress
                  max={100}
                  value={module.progress.percent}
                  aria-label="Module progress"
                />
                <ul className="mt-4 space-y-3">
                  {module.quizzes.map((quiz) => (
                    <li key={quiz.id}>
                      <Link className="text-link" to={`/quiz/${quiz.id}`}>
                        {quiz.title}
                      </Link>
                    </li>
                  ))}
                </ul>
              </div>
              {user?.role !== "student" && <AssignModule module={module.id} />}
            </aside>
          </div>
        </>
      )}
    </Load>
  );
}

function QuizForm({ quiz }: { quiz: Quiz }) {
  const { user } = useAuth();
  const [key, setKey] = useState(() => crypto.randomUUID());
  const [result, setResult] = useState<Attempt>();
  if (result)
    return (
      <div className="stack">
        <div className="card">
          <h2>{result.passed ? "Quiz passed" : "Keep practicing"}</h2>
          <p className="big-number">{result.score_percent}%</p>
          <p>
            {result.correct_count} of {result.question_count} correct
          </p>
        </div>
        {result.answers.map((answer) => (
          <section className="card" key={answer.question}>
            <h2>
              {
                quiz.questions.find((item) => item.id === answer.question)
                  ?.prompt
              }
            </h2>
            <span className={`tag ${answer.correct ? "success" : "warning"}`}>
              {answer.correct ? "Correct" : "Incorrect"}
            </span>
            <p className="mt-2">{answer.explanation}</p>
          </section>
        ))}
        <button
          className="button secondary w-fit"
          onClick={() => {
            setResult(undefined);
            setKey(crypto.randomUUID());
          }}
        >
          Try again
        </button>
      </div>
    );
  if (!quiz.questions.length) return <Empty>This quiz has no questions.</Empty>;
  if (user?.role !== "student")
    return (
      <div className="stack">
        {quiz.questions.map((question) => (
          <article key={question.id} className="card">
            <h2>{question.prompt}</h2>
            <ul className="list-disc pl-5">
              {question.choices.map((choice) => (
                <li key={choice.id}>{choice.text}</li>
              ))}
            </ul>
          </article>
        ))}
      </div>
    );
  return (
    <Form
      label="Submit answers"
      action={async (data) => {
        const answers = quiz.questions.map((question) => ({
          question: question.id,
          choice: Number(data.get(String(question.id))),
        }));
        setResult(
          await submit<Attempt>(`quizzes/${quiz.id}/attempts/`, {
            submission_key: key,
            answers,
          }),
        );
      }}
    >
      {quiz.questions.map((question) => (
        <fieldset key={question.id} className="card choices">
          <legend>{question.prompt}</legend>
          {question.choices.map((choice) => (
            <label className="checkbox" key={choice.id}>
              <input
                type="radio"
                name={String(question.id)}
                value={choice.id}
                required
              />{" "}
              {choice.text}
            </label>
          ))}
        </fieldset>
      ))}
    </Form>
  );
}

export function QuizPage() {
  const { id } = useParams();
  const state = useResource<Quiz>(`quizzes/${id}/`);
  return (
    <Load state={state}>
      {(quiz) => (
        <section className="max-w-3xl">
          <Link className="text-link" to={`/learn/${quiz.module_id}`}>
            ← Back to module
          </Link>
          <Heading
            title={quiz.title}
            detail={`Pass with ${quiz.pass_percent}% or higher. Review the explanations after submitting.`}
          />
          <QuizForm key={quiz.id} quiz={quiz} />
        </section>
      )}
    </Load>
  );
}
