// Types come from schema.ts, which is generated from the server's OpenAPI schema.
// Regenerate with `make api-types`; do not edit schema.ts by hand.
import type { components } from "./schema";

export type Health = components["schemas"]["Health"];

export async function fetchHealth(): Promise<Health> {
  const response = await fetch("/api/v1/health");
  // A 503 still carries a Health body that says what is wrong.
  if (response.ok || response.status === 503) {
    return (await response.json()) as Health;
  }
  throw new Error(`Health check failed with status ${response.status}`);
}
