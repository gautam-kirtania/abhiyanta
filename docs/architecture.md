# Architecture

This describes the intended design. The [README](../README.md) says what is built.

## Two halves

The **control plane** owns all state and makes all decisions. It is one Python codebase
run as three roles: `api` (REST, event stream, runner connections), `worker` (queue,
session state machine, sandbox lifecycle) and `gateway` (model and Git credentials,
metering). On one host, a single process runs with role `all`.

A **sandbox** is disposable and untrusted. It holds the runner, a coding agent and a copy
of the repository. The runner dials out to the control plane over a WebSocket, so
sandboxes need no open ports. It talks to the agent with the Agent Client Protocol.

## The browser is only a viewer

Each step an agent takes becomes a numbered event, saved before anyone sees it. A browser
loads history and then follows new events from the last number it holds, so closing it
never affects a running task.

## Session states

```mermaid
stateDiagram-v2
    [*] --> queued
    queued --> starting
    starting --> running
    starting --> failed
    running --> idle: turn finished
    running --> needs_you: agent asks
    running --> failed: sandbox lost
    idle --> running: prompt
    idle --> suspended: quiet
    needs_you --> running: answer
    needs_you --> suspended: no reply
    suspended --> starting: prompt or late answer
    failed --> starting: retry
```

A session that is not starting or running can also be cancelled or archived. The rules
are in `backend/protocol/src/abhiyanta_protocol/sessions.py`.

## Choices

- PostgreSQL holds state, the event log and (later) the job queue. No other broker at first.
- Server-sent events go down, HTTP goes up, and a WebSocket is used only for the terminal.
- OpenCode is the default agent. Other agents are added as adapters.
- Sandboxes come from a driver: Docker on one host, or Kubernetes.
