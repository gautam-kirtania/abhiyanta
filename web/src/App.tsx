import { useQuery } from "@tanstack/react-query";

import { fetchHealth, type Health } from "./api/client";

const DATABASE_MESSAGES: Record<Health["database"], string> = {
  ok: "Connected",
  unreachable: "Cannot be reached",
  unsafe_role: "Connected as a role that bypasses row-level security",
};

export function App() {
  const health = useQuery({ queryKey: ["health"], queryFn: fetchHealth, refetchInterval: 10_000 });

  return (
    <main>
      <h1>Abhiyanta</h1>
      <p>Remote agentic coding. This is the project skeleton; sessions are not built yet.</p>

      <section aria-live="polite">
        <h2>Server</h2>
        {health.isPending && <p>Checking…</p>}
        {health.isError && <p>The API is not responding.</p>}
        {health.isSuccess && (
          <dl>
            <dt>Version</dt>
            <dd>{health.data.version}</dd>
            <dt>Database</dt>
            <dd>{DATABASE_MESSAGES[health.data.database]}</dd>
          </dl>
        )}
      </section>
    </main>
  );
}
