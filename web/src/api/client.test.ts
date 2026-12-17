import { afterEach, expect, test, vi } from "vitest";

import { fetchHealth, type Health } from "./client";

const healthy: Health = { status: "ok", version: "0.1.0", database: "ok" };

afterEach(() => {
  vi.unstubAllGlobals();
});

function respondWith(response: Response) {
  const fetchMock = vi.fn().mockResolvedValue(response);
  vi.stubGlobal("fetch", fetchMock);
  return fetchMock;
}

test("asks the versioned health endpoint", async () => {
  const fetchMock = respondWith(Response.json(healthy));

  await fetchHealth();

  expect(fetchMock).toHaveBeenCalledWith("/api/v1/health");
});

test("returns the body of a healthy response", async () => {
  respondWith(Response.json(healthy));

  await expect(fetchHealth()).resolves.toEqual(healthy);
});

test("returns the body of a 503, which explains what is wrong", async () => {
  const body: Health = { status: "unavailable", version: "0.1.0", database: "unsafe_role" };
  respondWith(Response.json(body, { status: 503 }));

  await expect(fetchHealth()).resolves.toEqual(body);
});

test.each([404, 500, 502])("throws on status %i", async (status) => {
  respondWith(new Response("error", { status }));

  await expect(fetchHealth()).rejects.toThrow(`status ${status}`);
});

test("passes network failures on", async () => {
  vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new TypeError("Failed to fetch")));

  await expect(fetchHealth()).rejects.toThrow("Failed to fetch");
});
