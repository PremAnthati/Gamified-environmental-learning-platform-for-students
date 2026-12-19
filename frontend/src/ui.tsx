import { useEffect, useState, type FormEvent, type ReactNode } from "react";
import { ArrowLeft, ArrowRight, LoaderCircle } from "lucide-react";
import { api, friendlyError, type Page } from "./api";

export function useResource<T>(url: string | null) {
  const [version, setVersion] = useState(0);
  const [state, setState] = useState<{
    url: string;
    data?: T;
    error?: string;
  }>();
  useEffect(() => {
    if (!url) return;
    const controller = new AbortController();
    api<T>(url, { signal: controller.signal })
      .then((data) => setState({ url, data }))
      .catch((error) => {
        if (!controller.signal.aborted)
          setState({ url, error: friendlyError(error) });
      });
    return () => controller.abort();
  }, [url, version]);
  const visible = state?.url === url ? state : undefined;
  return {
    ...visible,
    loading: !!url && !visible,
    refresh: () => setVersion((value) => value + 1),
  };
}

export function Load<T>({
  state,
  children,
}: {
  state: { data?: T; loading?: boolean; error?: string; refresh?: () => void };
  children: (data: T) => ReactNode;
}) {
  if (state.error)
    return (
      <div className="notice error" role="alert">
        {state.error}{" "}
        {state.refresh && (
          <button className="text-link" onClick={state.refresh}>
            Try again
          </button>
        )}
      </div>
    );
  if (state.loading)
    return (
      <p className="status">
        <LoaderCircle className="spinner" size={17} /> Loading…
      </p>
    );
  return state.data === undefined ? null : children(state.data);
}

export function Empty({ children }: { children: ReactNode }) {
  return <p className="card empty">{children}</p>;
}

export function Heading({
  title,
  detail,
  action,
}: {
  title: string;
  detail?: string;
  action?: ReactNode;
}) {
  return (
    <header className="page-heading">
      <div>
        <h1>{title}</h1>
        {detail && <p>{detail}</p>}
      </div>
      {action}
    </header>
  );
}

export function Pages<T>({
  page,
  value,
  change,
}: {
  page: Page<T>;
  value: number;
  change: (page: number) => void;
}) {
  if (!page.next && !page.previous) return null;
  return (
    <nav className="pagination" aria-label="Pages">
      <button
        className="button secondary"
        disabled={!page.previous}
        onClick={() => change(value - 1)}
      >
        <ArrowLeft size={16} /> Previous
      </button>
      <span>Page {value}</span>
      <button
        className="button secondary"
        disabled={!page.next}
        onClick={() => change(value + 1)}
      >
        Next <ArrowRight size={16} />
      </button>
    </nav>
  );
}

export function Form({
  action,
  children,
  label,
  className = "",
}: {
  action: (data: FormData) => Promise<string | void>;
  children: ReactNode;
  label: string;
  className?: string;
}) {
  const [busy, setBusy] = useState(false);
  const [status, setStatus] = useState<{ text: string; failed?: boolean }>();
  async function send(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const values = new FormData(event.currentTarget);
    setBusy(true);
    setStatus(undefined);
    try {
      const text = await action(values);
      if (text) setStatus({ text });
    } catch (error) {
      setStatus({ text: friendlyError(error), failed: true });
    } finally {
      setBusy(false);
    }
  }
  return (
    <form onSubmit={send} className={`form ${className}`}>
      {children}
      {status && (
        <p
          className={`notice ${status.failed ? "error" : ""}`}
          role={status.failed ? "alert" : "status"}
        >
          {status.text}
        </p>
      )}
      <button className="button primary" disabled={busy} type="submit">
        {busy ? "Working…" : label}
      </button>
    </form>
  );
}

export const input = (data: FormData, key: string) =>
  String(data.get(key) ?? "");
export const dateLabel = (value: string) =>
  new Intl.DateTimeFormat(undefined, {
    dateStyle: "medium",
    timeZone: "UTC",
  }).format(new Date(value));
