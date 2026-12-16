# Publishing your docs as a wiki

Your plugin's user docs live in this repository, in `docs/`, next to the code they describe. A docs site can publish them: [openbot.party](https://openbot.party/plugins/) shows the docs of the plugins it hosts pages for, as a small wiki under `/plugins/<slug>/`. This file is the format that site reads.

`docs/site.json` decides what is published. Nothing in `docs/` is shown unless it is listed there, so developer notes such as `GUIDE.md`, `CONTRACT.md` and `CATALOGUE.md` stay private by default.

## The pinned version is the one shown

The site reads your docs at the exact commit your catalogue entry pins: `source_revision` in `catalogue-entry.json` (see [CATALOGUE.md](CATALOGUE.md)). Never a branch, never a tag. So:

- **Docs ship with the release.** Update `docs/` in the same commits as the change it describes, before you tag. Docs pushed to `main` after the release appear only with the next release that reaches the catalogue.
- **What people read matches what they install.** The page shows the version and commit it was read from.
- **An entry without `source_revision` gets no wiki pages.** The starter's `catalogue-entry.json` always includes it.

## `docs/site.json`

```json
{
  "pages": [
    { "file": "USING.md", "title": "Using Acme Weather" },
    { "file": "SETTINGS.md", "title": "Settings" },
    { "file": "FAQ.md", "title": "Questions", "slug": "faq" }
  ]
}
```

| Field | Rules |
|---|---|
| `pages` | An array, in the order the sidebar shows them. At most 30; extra entries are ignored. |
| `file` | A Markdown file directly in `docs/`: letters, digits, `_` and `-`, ending in `.md`, starting with a letter or digit. No folders, no `..`. |
| `title` | The sidebar label, 1 to 64 characters. |
| `slug` | Optional. The page's address, `/plugins/<plugin>/<slug>`: lowercase letters, digits and `-`, at most 48 characters. Defaults to the file name without `.md`, lowercased, with `_` turned into `-` (`WEATHER_ALERTS.md` → `weather-alerts`). |

An entry that breaks a rule is skipped. Two entries with the same slug: the first wins. The slugs `index` and `overview` are reserved, because the site's own landing page for your plugin is "Overview". A `site.json` that isn't valid JSON, or has no `pages` array, publishes nothing.

`python scripts/check_site_docs.py` checks all of this, and CI runs it on every build, so a mistake fails the build instead of quietly hiding a page.

## Writing the pages

Pages are GitHub-flavoured Markdown: headings, lists, tables, fenced code, block quotes and images all work. A few things are different from how GitHub shows the same file:

- **No raw HTML.** HTML tags are removed and the text between them is kept, so `<p align="center"><img src="logo.png"></p>` shows nothing. Use Markdown instead: `![Acme Weather logo](logo.png)`. `<details>`, `<br>` and comments are dropped the same way.
- **The first `# Heading` is the page title** (the browser tab and search results). Without one, the `title` from `site.json` is shown as the heading. Use one `#` heading per page, then `##` and below.
- **Every heading gets an anchor** the way GitHub makes them (`## Connect to openHop` → `#connect-to-openhop`), so links like `SETUP.md#connect-to-openhop` keep working.

### Links

| You write | It becomes |
|---|---|
| `[Settings](SETTINGS.md)`, `./SETTINGS.md#mqtt` (a file listed in `site.json`) | The wiki page: `/plugins/<plugin>/settings#mqtt` |
| `[design](DESIGN.md)`, `../README.md` (anything else in the repo, relative to `docs/`) | That file on GitHub, at the pinned commit |
| `/LICENSE` (leading `/`) | From the repository root, at the pinned commit |
| `https://…`, `mailto:…`, `#anchor` | Kept as written |
| `http://…`, `javascript:…`, `//host/…`, anything else | Dropped: the link text is shown without a link |

### Images

| You write | It becomes |
|---|---|
| `![alt](logo.png)`, `../ui/icon.png` (relative) | Loaded from `raw.githubusercontent.com` at the pinned commit |
| `![alt](https://…)` | Kept |
| `http://…`, `data:…`, anything else | Dropped: the alt text is shown instead |

Always write alt text. Keep images in the repository rather than hot-linking them, so they are pinned along with the text.

### Size

Each page is read up to 256 KB, and `site.json` up to 64 KB. A larger file isn't shown.

## What goes in the user docs

Write for someone running a repeater, not for someone reading the code: what the plugin does, how to install and set it up, every setting, what it stores and sends, and what to do when something goes wrong. Keep developer notes in files you don't list.

The site adds its own landing page ("Overview") above your pages, with the install steps, so your pages don't need to repeat how to install through a catalogue. Say anything specific to your plugin, such as a token it needs or a first-run step.

The site also links each page to "Edit this page on GitHub", at `main`.
