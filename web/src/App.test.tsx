import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";

import type { Health } from "./api/client";
import { App } from "./App";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
  vi.useRealTimers();
});

function renderApp() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  render(
    <QueryClientProvider client={client}>
      <App />
    </QueryClientProvider>,
  );
}

function renderWithResponse(response: Response) {
  const fetchMock = vi.fn().mockResolvedValue(response);
  vi.stubGlobal("fetch", fetchMock);
  renderApp();
  return fetchMock;
}

function health(database: Health["database"]): Health {
  return { status: database === "ok" ? "ok" : "unavailable", version: "0.1.0", database };
}

test("names the product", () => {
  vi.stubGlobal("fetch", vi.fn(() => new Promise(() => {})));
  renderApp();

  expect(screen.getByRole("heading", { level: 1, name: "Abhiyanta" })).toBeTruthy();
});

test("says it is checking while the request is in flight", () => {
  vi.stubGlobal("fetch", vi.fn(() => new Promise(() => {})));
  renderApp();

  expect(screen.getByText("Checking…")).toBeTruthy();
});

test("shows a healthy server", async () => {
  renderWithResponse(Response.json(health("ok")));

  expect(await screen.findByText("Connected")).toBeTruthy();
  expect(screen.getByText("0.1.0")).toBeTruthy();
  expect(screen.queryByText("Checking…")).toBeNull();
});

test.each([
  ["unreachable", "Cannot be reached"],
  ["unsafe_role", "Connected as a role that bypasses row-level security"],
] as const)("explains a %s database", async (database, message) => {
  renderWithResponse(Response.json(health(database), { status: 503 }));

  expect(await screen.findByText(message)).toBeTruthy();
});

test("says when the API does not respond", async () => {
  renderWithResponse(new Response("bad gateway", { status: 502 }));

  expect(await screen.findByText("The API is not responding.")).toBeTruthy();
});

test("says when the network fails", async () => {
  vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));
  renderApp();

  expect(await screen.findByText("The API is not responding.")).toBeTruthy();
});

test("announces status changes to screen readers", async () => {
  renderWithResponse(Response.json(health("ok")));

  await screen.findByText("Connected");
  const region = screen.getByRole("heading", { name: "Server" }).closest("section");
  expect(region?.getAttribute("aria-live")).toBe("polite");
});

test("checks again every ten seconds", async () => {
  vi.useFakeTimers({ shouldAdvanceTime: true });
  const fetchMock = vi.fn(async () => Response.json(health("ok")));
  vi.stubGlobal("fetch", fetchMock);
  renderApp();

  await screen.findByText("Connected");
  expect(fetchMock).toHaveBeenCalledTimes(1);

  await vi.advanceTimersByTimeAsync(10_000);
  expect(fetchMock).toHaveBeenCalledTimes(2);
});

test("updates when the database comes back", async () => {
  vi.useFakeTimers({ shouldAdvanceTime: true });
  const fetchMock = vi
    .fn()
    .mockResolvedValueOnce(Response.json(health("unreachable"), { status: 503 }))
    .mockResolvedValue(Response.json(health("ok")));
  vi.stubGlobal("fetch", fetchMock);
  renderApp();

  await screen.findByText("Cannot be reached");
  await vi.advanceTimersByTimeAsync(10_000);
  expect(await screen.findByText("Connected")).toBeTruthy();
});
