# Repository guide for coding agents

## Scope

This repository (`Osynicite/.github`) contains organization-wide defaults and reusable Rust automation. It is not a Rust application and has no `Cargo.toml`. Do not add product code here.

Read `docs/maintenance-plan.md` before changing the organization profile, community health files, shared Actions, or starter workflows.

## Layout and platform rules

- `profile/README.md` is the public organization profile. Keep it a short, factual project index.
- `.github/ISSUE_TEMPLATE/`, `.github/FUNDING.yml`, and `.github/pull_request_template.md` are the paths GitHub reads for default templates and funding.
- Root `SECURITY.md`, `SUPPORT.md`, `CONTRIBUTING.md`, and `CODE_OF_CONDUCT.md` are default community health files.
- `workflow-templates/*.yml` plus matching `*.properties.json` are starter workflows that maintainers add manually. They are not active workflows.
- `.github/workflows/` runs only in this repository. `actions/` contains composite Actions that other repositories invoke with `Osynicite/.github/actions/<name>@main`.
- Never describe the old root `workflows/` directory, local `./.github/actions/` references, or automatically copied CI as supported behavior.

## Documentation rules

- Write concise, concrete Chinese by default. A translation is allowed only when an owner will keep it synchronized; do not add truncated or placeholder translations.
- Do not use decorative emoji in headings, lists, badges, or marketing copy.
- Do not claim performance, compatibility, production readiness, maintenance activity, response times, or support versions without current, reproducible evidence.
- Do not add placeholder emails, links to nonexistent files, or promises such as “更多内容即将推出”.
- Commands in code blocks must be runnable from the documented directory. Mark illustrative values as examples.
- Describe projects from their current README and release state, not from old organization copy.

## Required validation

```sh
python -m pip install pyyaml
python scripts/validate.py
```

For workflow, Action, or template edits, also run `actionlint` (version 1.7.12 or newer). The validator intentionally rejects legacy paths, placeholders, broken local Markdown links, malformed forms, and decorative emoji.

Do not add tokens, credentials, private osu! databases, local user paths, or generated caches. Keep each change reviewable: one concern per commit or pull request.
