# AGENTS.md

Instructions for AI coding agents (Claude Code, Codex, Copilot and others)
working in this repository. People are welcome to read it too.

Follow [CONTRIBUTING.md](https://github.com/texasmesh/.github/blob/main/CONTRIBUTING.md).
The rules below are the ones agents most often get wrong.

This repository is the template other plugins are made from, and it owns the
project's plugin standards. Read "This repository owns the standards"
below before you change a doc. (In a plugin made from the starter, delete
this paragraph and that section.)

## Setup and checks

```sh
python -m pip install -e ".[dev]"
python -m ruff check .
python -m pytest -q
python scripts/check_site_docs.py
```

All three must pass before you say the work is done. CI runs the same
commands. Report what you ran and the result; don't say tests pass without
running them.

## Standards to follow

Read these before changing code, and follow them. They are the project's
standards, not suggestions; where they differ from your habits, they win.

- **[openHop plugin facts](docs/GUIDE.md)**
  (`docs/GUIDE.md` in this repository).
  The rules agents most often break:
  - The page shares openHop's admin origin. Build DOM with `h()` in
    `ui/js/api.js` and set text with `textContent`. Never use `innerHTML`,
    inline script or style, or load anything from another site.
  - The example service uses no openHop API token. A feature that seems to
    need one starts with an issue.
  - Read the whole saved config, change it, and save all of it back.
    Write `runtime.json` atomically.
  - Stop quickly on SIGTERM; persist state before anything that restarts the
    plugin.
  - A new `ui/` subdirectory needs its own line in
    `[tool.setuptools.data-files]` in `pyproject.toml`.
- **`docs/CONTRACT.md`:** the shapes of `config.json`, the command mailbox and
  `runtime.json`, and the placeholder names. Change a shape only with a
  migration, a test for it, and an Upgrade note.
- **`docs/ATTRIBUTION.md`, `about/about.toml` and `docs/ABOUT.md`:** what
  leaves the repeater, and third-party licenses. Any new destination, data
  sent, dependency, font or bundled asset is added in the same PR.
- **`docs/SITE.md` and `docs/CATALOGUE.md`:** the rules for published docs and
  for listing a release. `docs/site.json` lists the pages published on
  openbot.party.
- **No radio:** the example service transmits nothing, so there is no airtime
  budget here. A plugin that transmits adds its own limits and tests them.
- **Match the code around you:** its naming, structure, error handling and
  test style.

### This repository owns the standards

- **Standards changes need an issue first.** `docs/GUIDE.md`,
  `docs/CONTRACT.md`, `docs/ABOUT.md`, `docs/SITE.md` and `docs/CATALOGUE.md`
  define the standard for every plugin made from the starter. A change to one
  changes the rule for all of them; don't make it as part of another task.
- **Placeholder names stay consistent.** The names in the table at the top of
  `docs/CONTRACT.md` (the `starter_example` package, the plugin id, the
  distribution, the console script, the display name, the repository) are
  what `scripts/rename.py` replaces. Use them only where you mean the
  placeholder, spell them exactly, and update the table with any change.
- **Plugins get their own `AGENTS.md`.** A plugin made from the starter should
  start from this file, then delete this section and fill in its own checks,
  standards documents and hard limits. `scripts/rename.py` rewrites
  placeholder names in every text file it scans, `AGENTS.md` included.

## Tests are required

- Every behaviour change gets a test. A bug fix gets a test that fails
  without the fix: run it before the fix and see it fail.
- Tests run offline and give the same result every time. Fake the network
  and the clock; never call real services or a real radio.
- Never delete, skip, or loosen a test (`xfail`, wider tolerances, weaker
  asserts) to make the suite pass. If a test is wrong, say so and explain.
- Keep `tests/test_rename.py` and `tests/test_site_docs.py` passing, and give
  new example behaviour a test: plugin authors copy what they find here. Use
  `tests/openhop_fake.py`, not a real openHop.

## Scope

- Change only what the task needs. No drive-by refactors, renames or
  reformatting.
- Don't add dependencies without asking.
- Don't bump the version or edit release sections of `CHANGELOG.md`. Add an
  entry under `## Unreleased` instead.
- New docs pages that should appear on openbot.party go in `docs/site.json`
  (see `docs/SITE.md` for the rules).
- Don't hand-edit `ui/about.json`. Edit `about/about.toml`, then regenerate:
  `python -m build --wheel`, `python scripts/make_sbom.py dist/*.whl --out
  dist/sbom.cdx.json`, then `python scripts/make_about.py --sbom
  dist/sbom.cdx.json --out ui/about.json`. CI only warns when the committed
  copy is stale; keep it current anyway.

## Data and secrets

- Never commit or print secrets, keys, or real mesh data (node names,
  positions, messages).
- In examples and tests, use the callsign `N0CALL` and made-up node names.

## Pull requests

Fill in the PR template, including the **AI use** section. The person who
opens the PR answers for it, so make the description say what changed, why,
and exactly how it was tested.
