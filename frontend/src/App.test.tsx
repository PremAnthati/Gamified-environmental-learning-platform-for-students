import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, expect, test, vi } from "vitest";
import App from "./App";
import { AuthProvider } from "./Auth";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

function mount(path: string) {
  render(
    <MemoryRouter initialEntries={[path]}>
      <AuthProvider>
        <App />
      </AuthProvider>
    </MemoryRouter>,
  );
}

test("offers account creation on the public landing page", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn().mockResolvedValue(new Response("{}", { status: 403 })),
  );
  mount("/");
  expect(
    await screen.findByRole("heading", {
      name: "Learn to care for the world around you.",
    }),
  ).toBeVisible();
  expect(screen.getByRole("link", { name: "Start learning" })).toHaveAttribute(
    "href",
    "/register",
  );
});

test("private routes send an unauthenticated visitor to sign in", async () => {
  vi.stubGlobal(
    "fetch",
    vi.fn().mockResolvedValue(new Response("{}", { status: 403 })),
  );
  mount("/dashboard");
  expect(await screen.findByRole("heading", { name: "Sign in" })).toBeVisible();
});

test("sign-in field errors are announced", async () => {
  const fetch = vi.fn().mockImplementation(async (path: string) => {
    if (path.endsWith("csrf/")) return Response.json({ csrfToken: "test" });
    if (path.endsWith("login/"))
      return Response.json(
        { error: { details: { detail: "Invalid credentials." } } },
        { status: 401 },
      );
    return Response.json({}, { status: 403 });
  });
  vi.stubGlobal("fetch", fetch);
  const user = userEvent.setup();
  mount("/login");
  await user.type(screen.getByLabelText("Username"), "student");
  await user.type(screen.getByLabelText("Password"), "incorrect");
  await user.click(screen.getByRole("button", { name: "Sign in" }));
  expect(await screen.findByRole("alert")).toHaveTextContent(
    "Invalid credentials.",
  );
});
