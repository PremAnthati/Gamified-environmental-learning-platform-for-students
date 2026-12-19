import {
  createContext,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import { Link, useNavigate, useSearchParams } from "react-router-dom";
import { api, ApiError, friendlyError, submit, update, type User } from "./api";
import { Form, Heading, input } from "./ui";

const Auth = createContext<{
  user: User | null;
  loading: boolean;
  error: string;
  setUser: (user: User | null) => void;
} | null>(null);
export function useAuth() {
  const context = useContext(Auth);
  if (!context) throw new Error("Missing authentication provider");
  return context;
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  useEffect(() => {
    const controller = new AbortController();
    api<User>("auth/me/", { signal: controller.signal })
      .then(setUser)
      .catch((error) => {
        if (
          !controller.signal.aborted &&
          (!(error instanceof ApiError) || ![401, 403].includes(error.status))
        ) {
          setError(friendlyError(error));
        }
      })
      .finally(() => {
        if (!controller.signal.aborted) setLoading(false);
      });
    return () => controller.abort();
  }, []);
  const value = useMemo(
    () => ({ user, loading, error, setUser }),
    [user, loading, error],
  );
  return <Auth.Provider value={value}>{children}</Auth.Provider>;
}

type Mode =
  "login" | "register" | "verify" | "resend" | "reset-request" | "reset";
const titles: Record<Mode, string> = {
  login: "Sign in",
  register: "Create your account",
  verify: "Verify your email",
  resend: "Resend verification",
  "reset-request": "Request a password reset",
  reset: "Choose a new password",
};
const endpoints: Record<Mode, string> = {
  login: "login",
  register: "register",
  verify: "verify",
  resend: "verify/resend",
  "reset-request": "reset/request",
  reset: "reset",
};
export function AuthPage({ mode }: { mode: Mode }) {
  const [params] = useSearchParams();
  const navigate = useNavigate();
  const { setUser } = useAuth();
  const hasToken = mode === "verify" || mode === "reset";
  async function send(data: FormData) {
    const payload = Object.fromEntries(data);
    const body = hasToken
      ? { ...payload, user: params.get("user"), token: params.get("token") }
      : payload;
    if (mode === "login") {
      const user = await submit<User>("auth/login/", body);
      setUser(user);
      navigate("/dashboard");
    } else {
      const response = await submit<{ detail: string }>(
        `auth/${endpoints[mode]}/`,
        body,
      );
      return response.detail;
    }
  }
  return (
    <section className="auth-page">
      <div className="card auth-card">
        <Heading title={titles[mode]} />
        {hasToken && (!params.get("token") || !params.get("user")) ? (
          <p className="notice error" role="alert">
            Use the link from your email.
          </p>
        ) : (
          <Form key={mode} action={send} label={titles[mode]}>
            {(mode === "login" || mode === "register") && (
              <label>
                Username
                <input
                  name="username"
                  autoComplete="username"
                  maxLength={150}
                  required
                />
              </label>
            )}
            {(mode === "register" ||
              mode === "resend" ||
              mode === "reset-request") && (
              <label>
                Email
                <input
                  name="email"
                  type="email"
                  autoComplete="email"
                  required
                />
              </label>
            )}
            {(mode === "login" || mode === "register" || mode === "reset") && (
              <label>
                {mode === "reset" ? "New password" : "Password"}
                <input
                  name="password"
                  type="password"
                  autoComplete={
                    mode === "login" ? "current-password" : "new-password"
                  }
                  minLength={mode === "login" ? undefined : 8}
                  maxLength={256}
                  required
                />
              </label>
            )}
          </Form>
        )}
        <div className="auth-links">
          {mode !== "login" && <Link to="/login">Sign in</Link>}
          {mode === "login" && (
            <>
              <Link to="/register">Create an account</Link>
              <Link to="/reset-request">Forgot your password?</Link>
              <Link to="/resend">Resend verification email</Link>
            </>
          )}
        </div>
      </div>
    </section>
  );
}

export function Profile() {
  const { user, setUser } = useAuth();
  if (!user) return null;
  return (
    <>
      <Heading
        title="Profile and settings"
        detail="Manage your name and global leaderboard visibility."
      />
      <div className="card max-w-xl">
        <p className="mb-4">
          <strong>{user.username}</strong> · {user.role}
        </p>
        <Form
          label="Save settings"
          action={async (data) => {
            const body: Record<string, string | boolean> = {
              first_name: input(data, "first_name"),
              last_name: input(data, "last_name"),
            };
            const leaderboard = data.has("show_on_leaderboard");
            if (leaderboard !== user.show_on_leaderboard)
              body.show_on_leaderboard = leaderboard;
            setUser(await update<User>("auth/me/", body));
            return "Settings saved.";
          }}
        >
          <label>
            First name
            <input
              name="first_name"
              maxLength={150}
              defaultValue={user.first_name}
            />
          </label>
          <label>
            Last name
            <input
              name="last_name"
              maxLength={150}
              defaultValue={user.last_name}
            />
          </label>
          <label>
            Email
            <input value={user.email} type="email" readOnly />
          </label>
          {user.role === "student" && (
            <label className="checkbox">
              <input
                name="show_on_leaderboard"
                type="checkbox"
                defaultChecked={user.show_on_leaderboard}
              />{" "}
              Show my username and points in the global leaderboard
            </label>
          )}
        </Form>
        <p className="mt-5">
          <Link to="/reset-request" className="text-link">
            Reset password
          </Link>
        </p>
      </div>
    </>
  );
}
