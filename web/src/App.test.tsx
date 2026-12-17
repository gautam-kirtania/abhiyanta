import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";

import { App } from "./App";

afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

function renderWithResponse(response: Response) {
  vi.stubGlobal("fetch", vi.fn().mockResolvedValue(response));
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } });
  render(
    <QueryClientProvider client={client}>
      <App />
    </QueryClientProvider>,
  );
}

test("shows a healthy server", async () => {
  renderWithResponse(Response.json({ status: "ok", version: "0.1.0", database: "ok" }));

  expect(await screen.findByText("Connected")).toBeTruthy();
  expect(screen.getByText("0.1.0")).toBeTruthy();
});

test("explains why the server is not ready", async () => {
  const body = { status: "unavailable", version: "0.1.0", database: "unreachable" };
  renderWithResponse(Response.json(body, { status: 503 }));

  expect(await screen.findByText("Cannot be reached")).toBeTruthy();
});

test("says when the API does not respond", async () => {
  renderWithResponse(new Response("bad gateway", { status: 502 }));

  expect(await screen.findByText("The API is not responding.")).toBeTruthy();
});
