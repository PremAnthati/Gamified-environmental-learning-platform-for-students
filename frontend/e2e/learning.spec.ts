import { expect, test, type Page } from "@playwright/test";
import { join } from "node:path";

const password = process.env.PRAKRUTHI_DEMO_PASSWORD;
const screenshots = process.env.PRAKRUTHI_SCREENSHOTS;

async function signIn(page: Page, username: string) {
  if (!password)
    throw new Error(
      "Set PRAKRUTHI_DEMO_PASSWORD for the seeded browser accounts.",
    );
  await page.goto("/login");
  await page.getByLabel("Username").fill(username);
  await page.getByLabel("Password", { exact: true }).fill(password);
  await page.getByRole("button", { name: "Sign in", exact: true }).click();
  await expect(page).toHaveURL(/\/dashboard$/);
}

test("landing page and keyboard navigation", async ({ page }) => {
  await page.goto("/");
  await expect(
    page.getByRole("heading", {
      name: "Learn to care for the world around you.",
    }),
  ).toBeVisible();
  await page.keyboard.press("Tab");
  await expect(
    page.getByRole("link", { name: "Skip to content" }),
  ).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page.locator("main")).toBeVisible();
  if (screenshots)
    await page.screenshot({
      path: join(screenshots, "landing.png"),
      fullPage: true,
    });
  await page.setViewportSize({ width: 390, height: 844 });
  await expect(
    page.getByRole("link", { name: "Start learning" }),
  ).toBeVisible();
});

test("student learning and role-scoped evidence review", async ({
  page,
  browser,
}) => {
  await signIn(page, "demo-student");
  await page.getByRole("link", { name: "Learn", exact: true }).click();
  const module = page.getByRole("article").filter({
    has: page.getByRole("heading", { name: "Climate change", exact: true }),
  });
  await module.getByRole("link", { name: "Open module" }).click();
  await page
    .getByRole("button", { name: "Mark lesson complete" })
    .first()
    .click();
  await expect(page.getByText("1 of 3 activities completed")).toBeVisible();
  await page
    .getByRole("link", { name: "Climate change knowledge check" })
    .click();
  await page.getByLabel("Average rainfall over several decades").check();
  await page
    .getByLabel("Replacing fossil-based electricity with wind power")
    .check();
  await page.getByRole("button", { name: "Submit answers" }).click();
  await expect(
    page.getByRole("heading", { name: "Quiz passed" }),
  ).toBeVisible();

  await page.getByRole("link", { name: "Challenges", exact: true }).click();
  await page.getByRole("link", { name: "View challenge" }).click();
  await page.getByLabel("Evidence photo").setInputFiles({
    name: "lunch-tally.png",
    mimeType: "image/png",
    buffer: Buffer.from(
      "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+/nCsAAAAASUVORK5CYII=",
      "base64",
    ),
  });
  await page.getByRole("button", { name: "Send for review" }).click();
  await expect(
    page.getByRole("status").filter({ hasText: "Submission status: pending." }),
  ).toBeVisible();

  const teacher = await browser.newPage();
  await signIn(teacher, "demo-teacher");
  await teacher.getByRole("link", { name: "Review submissions" }).click();
  await expect(
    teacher.getByRole("link", { name: "Open evidence photo" }),
  ).toBeVisible();
  await teacher
    .getByLabel("Review notes")
    .fill("Tally is legible and matches the instructions.");
  await teacher.getByRole("button", { name: "Record decision" }).click();
  await expect(
    teacher.getByRole("article").getByText("approved", { exact: true }),
  ).toBeVisible();
  await teacher.close();

  await page.getByRole("link", { name: "Notifications" }).click();
  await expect(page.getByText("Your submission was approved.")).toBeVisible();
  await page.getByRole("link", { name: "Dashboard", exact: true }).click();
  await expect(
    page
      .getByRole("article")
      .filter({ hasText: "Experience points" })
      .getByText("60", { exact: true }),
  ).toBeVisible();
  if (screenshots)
    await page.screenshot({
      path: join(screenshots, "student-dashboard.png"),
      fullPage: true,
    });
});

test("administrator dashboard exposes content and audit links", async ({
  page,
}) => {
  await signIn(page, "demo-admin");
  await expect(
    page.getByRole("heading", { name: "Platform dashboard" }),
  ).toBeVisible();
  await expect(
    page.getByRole("link", { name: "Review audit trail" }),
  ).toHaveAttribute("href", "/admin/challenges/review/");
});
