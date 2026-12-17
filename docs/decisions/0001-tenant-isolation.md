# 1. Keep organizations apart in the database

Status: accepted

## Context

One deployment serves many organizations. A missing filter in one query must not expose
another organization's data.

## Decision

- Every tenant-owned table has `org_id` and forced row-level security. A transaction sees
  only the organization named in `app.org_id`, and nothing if none is named.
- The API connects as `abhiyanta_app`, which owns no tables and cannot bypass row-level
  security. Migrations run as the owner. The readiness check fails for a role that could
  bypass it.
- Foreign keys between tenant-owned tables include `org_id`, because PostgreSQL's foreign
  key checks ignore row-level security. Without this, a row could point into another
  organization.
- The application may add and read events but not change or delete them. Deleting a
  session or organization removes its events.

## Consequences

`users` is not tenant-owned, so the API must limit what it returns from that table. Sign-in
will need to list a person's memberships before an organization is chosen, which needs one
more policy.
