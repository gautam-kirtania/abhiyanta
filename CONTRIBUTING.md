# Contributing

Thank you for helping. The project is at an early stage, so please open an issue before
starting anything large.

## Before you open a pull request

1. Set up as described in the [README](README.md).
2. Run `make db` and then `make check`.
3. If you changed an API model, run `make api-types` and commit the result.
4. Sign off each commit (`git commit -s`). This certifies the
   [Developer Certificate of Origin](https://developercertificate.org/).

## Changing the database

Create a migration from `backend/`:

```sh
uv run alembic -c db/alembic.ini revision --autogenerate -m "describe the change"
```

A new tenant-owned table must also:

- have an `org_id` column;
- enable and force row-level security, with a policy, in its migration;
- grant `abhiyanta_app` only the operations it needs;
- include `org_id` in every foreign key to another tenant-owned table;
- be added to the isolation tests in `backend/db/tests`.

Autogenerate does not write policies or grants, so add them by hand.
