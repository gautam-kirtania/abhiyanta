import { expect, test } from "@playwright/test";

// Runs against a live stack: the web app, the API and PostgreSQL.

test("the home page shows a healthy server", async ({ page }) => {
  const errors: string[] = [];
  page.on("pageerror", (error) => errors.push(error.message));

  await page.goto("/");

  await expect(page).toHaveTitle("Abhiyanta");
  await expect(page.getByRole("heading", { level: 1, name: "Abhiyanta" })).toBeVisible();
  await expect(page.getByText("Connected", { exact: true })).toBeVisible();
  expect(errors).toEqual([]);
});

test("the health endpoint is reachable through the web server", async ({ request }) => {
  const response = await request.get("/api/v1/health");

  expect(response.status()).toBe(200);
  expect(await response.json()).toMatchObject({ status: "ok", database: "ok" });
});

test("the API docs are served", async ({ request }) => {
  const response = await request.get("/api/v1/openapi.json");

  expect(response.ok()).toBe(true);
  expect((await response.json()).info.title).toBe("Abhiyanta");
});

test("app routes load the app instead of a 404", async ({ page }) => {
  const response = await page.goto("/sessions/does-not-exist-yet");

  expect(response?.status()).toBe(200);
  await expect(page.getByRole("heading", { level: 1, name: "Abhiyanta" })).toBeVisible();
});

test.describe("production web server", () => {
  test.skip(!process.env.E2E_PRODUCTION, "only the nginx container sets these headers");

  test("sends security headers", async ({ request }) => {
    const response = await request.get("/");
    const headers = response.headers();

    expect(headers["content-security-policy"]).toContain("default-src 'self'");
    expect(headers["content-security-policy"]).toContain("frame-ancestors 'none'");
    expect(headers["x-content-type-options"]).toBe("nosniff");
  });
});
