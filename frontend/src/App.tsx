import { useState, type ReactNode } from "react";
import {
  ArrowRight,
  BookOpen,
  Leaf,
  Menu,
  ShieldCheck,
  Sprout,
  X,
} from "lucide-react";
import {
  Link,
  Navigate,
  NavLink,
  Outlet,
  Route,
  Routes,
  useNavigate,
} from "react-router-dom";
import { friendlyError, submit, type Role } from "./api";
import { AuthPage, Profile, useAuth } from "./Auth";
import {
  ChallengePage,
  Challenges,
  EditChallenge,
  Submissions,
} from "./Challenges";
import {
  Badges,
  ClassroomPage,
  Classrooms,
  Dashboard,
  Leaderboard,
  Notifications,
} from "./Dashboards";
import { ModulePage, Modules, QuizPage } from "./Learning";

function Brand() {
  return (
    <Link to="/" className="brand">
      <span>
        <Leaf size={22} />
      </span>{" "}
      Prakruthi
    </Link>
  );
}

function Landing() {
  const { user } = useAuth();
  return (
    <>
      <div className="hero">
        <div className="hero-content">
          <h1>Learn to care for the world around you.</h1>
          <p>
            Explore environmental science, take on real-world challenges, and
            build habits you can carry beyond the classroom.
          </p>
          <div className="flex flex-wrap gap-3">
            <Link
              className="button hero-primary"
              to={user ? "/dashboard" : "/register"}
            >
              {user ? "Open dashboard" : "Start learning"}{" "}
              <ArrowRight size={18} />
            </Link>
            {!user && (
              <Link className="button hero-secondary" to="/login">
                Sign in
              </Link>
            )}
          </div>
        </div>
      </div>
      <section className="landing-details">
        <h2>Put what you learn into practice</h2>
        <div className="card-grid">
          <article className="card">
            <span className="icon-tile">
              <BookOpen size={23} />
            </span>
            <h3>Explore six topics</h3>
            <p>
              Study climate change, waste, renewable energy, water, biodiversity
              and sustainable living at your own pace.
            </p>
          </article>
          <article className="card">
            <span className="icon-tile">
              <Sprout size={23} />
            </span>
            <h3>Try an environmental activity</h3>
            <p>
              Observe what happens around you, record evidence, and get feedback
              from an educator.
            </p>
          </article>
          <article className="card">
            <span className="icon-tile">
              <ShieldCheck size={23} />
            </span>
            <h3>Follow your progress</h3>
            <p>
              See which lessons you have finished, review quiz explanations and
              earn badges for your work.
            </p>
          </article>
        </div>
      </section>
    </>
  );
}

function Layout() {
  const { user, setUser } = useAuth();
  const navigate = useNavigate();
  const [open, setOpen] = useState(false);
  const [error, setError] = useState("");
  const links = user
    ? [
        ["/dashboard", "Dashboard"],
        ["/learn", "Learn"],
        ["/challenges", "Challenges"],
        ["/classrooms", "Classrooms"],
        ["/leaderboard", "Leaderboard"],
        ...(user.role === "student"
          ? [
              ["/badges", "Achievements"],
              ["/notifications", "Notifications"],
            ]
          : []),
        ["/submissions", user.role === "student" ? "Submissions" : "Review"],
        ["/profile", "Profile"],
      ]
    : [];
  return (
    <>
      <a className="skip-link" href="#content">
        Skip to content
      </a>
      <header className="topbar">
        <div className="topbar-inner">
          <Brand />
          {user ? (
            <>
              <button
                className="menu-button button secondary"
                aria-expanded={open}
                aria-controls="site-navigation"
                aria-label={open ? "Close navigation" : "Open navigation"}
                onClick={() => setOpen(!open)}
              >
                {open ? <X size={20} /> : <Menu size={20} />}
              </button>
              <nav
                id="site-navigation"
                className={`nav-links ${open ? "open" : ""}`}
                aria-label="Main navigation"
              >
                {links.map(([path, label]) => (
                  <NavLink
                    key={path}
                    to={path ?? "/"}
                    onClick={() => setOpen(false)}
                  >
                    {label}
                  </NavLink>
                ))}
                <button
                  className="button secondary"
                  onClick={async () => {
                    try {
                      await submit("auth/logout/");
                      setUser(null);
                      setOpen(false);
                      navigate("/");
                    } catch (failure) {
                      setError(friendlyError(failure));
                    }
                  }}
                >
                  Sign out
                </button>
              </nav>
            </>
          ) : (
            <div className="flex items-center gap-3">
              <Link className="text-link" to="/login">
                Sign in
              </Link>
              <Link className="button primary compact" to="/register">
                Join Prakruthi
              </Link>
            </div>
          )}
        </div>
      </header>
      <main id="content" className="main">
        {error && (
          <p className="notice error" role="alert">
            {error}
          </p>
        )}
        <Outlet />
      </main>
      <footer className="footer">
        <Brand />
        <a href="/api/v1/docs/">API documentation</a>
      </footer>
    </>
  );
}

function RequireAuth({
  roles,
  children,
}: {
  roles?: Role[];
  children: ReactNode;
}) {
  const { user, loading, error } = useAuth();
  if (loading) return <p className="status">Loading account…</p>;
  if (error)
    return (
      <p className="notice error" role="alert">
        {error}
      </p>
    );
  if (!user) return <Navigate to="/login" replace />;
  if (roles && !roles.includes(user.role))
    return <Navigate to="/dashboard" replace />;
  return children;
}

const educators: Role[] = ["teacher", "administrator"];
export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route index element={<Landing />} />
        <Route path="login" element={<AuthPage mode="login" />} />
        <Route path="register" element={<AuthPage mode="register" />} />
        <Route path="verify" element={<AuthPage mode="verify" />} />
        <Route path="resend" element={<AuthPage mode="resend" />} />
        <Route
          path="reset-request"
          element={<AuthPage mode="reset-request" />}
        />
        <Route path="reset" element={<AuthPage mode="reset" />} />
        <Route
          path="dashboard"
          element={
            <RequireAuth>
              <Dashboard />
            </RequireAuth>
          }
        />
        <Route
          path="learn"
          element={
            <RequireAuth>
              <Modules />
            </RequireAuth>
          }
        />
        <Route
          path="learn/:id"
          element={
            <RequireAuth>
              <ModulePage />
            </RequireAuth>
          }
        />
        <Route
          path="quiz/:id"
          element={
            <RequireAuth>
              <QuizPage />
            </RequireAuth>
          }
        />
        <Route
          path="challenges"
          element={
            <RequireAuth>
              <Challenges />
            </RequireAuth>
          }
        />
        <Route
          path="challenges/new"
          element={
            <RequireAuth roles={educators}>
              <EditChallenge />
            </RequireAuth>
          }
        />
        <Route
          path="challenges/:id"
          element={
            <RequireAuth>
              <ChallengePage />
            </RequireAuth>
          }
        />
        <Route
          path="challenges/:id/edit"
          element={
            <RequireAuth roles={educators}>
              <EditChallenge />
            </RequireAuth>
          }
        />
        <Route
          path="submissions"
          element={
            <RequireAuth>
              <Submissions />
            </RequireAuth>
          }
        />
        <Route
          path="classrooms"
          element={
            <RequireAuth>
              <Classrooms />
            </RequireAuth>
          }
        />
        <Route
          path="classrooms/:id"
          element={
            <RequireAuth roles={educators}>
              <ClassroomPage />
            </RequireAuth>
          }
        />
        <Route
          path="leaderboard"
          element={
            <RequireAuth>
              <Leaderboard />
            </RequireAuth>
          }
        />
        <Route
          path="badges"
          element={
            <RequireAuth>
              <Badges />
            </RequireAuth>
          }
        />
        <Route
          path="notifications"
          element={
            <RequireAuth>
              <Notifications />
            </RequireAuth>
          }
        />
        <Route
          path="profile"
          element={
            <RequireAuth>
              <Profile />
            </RequireAuth>
          }
        />
        <Route
          path="*"
          element={
            <section className="card">
              <h1>Page not found</h1>
              <Link className="text-link" to="/">
                Return home
              </Link>
            </section>
          }
        />
      </Route>
    </Routes>
  );
}
