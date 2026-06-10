---
name: document-runtime-screenshots
description: Capture real, privacy-safe screenshots of running web, desktop, or mobile apps and embed them into README.md, docs, tutorials, changelogs, release notes, or usage guides. Use when documentation needs actual project screenshots, demo images, visual proof, app previews, or images from a local running project. For desktop or mobile screenshots, ask for explicit user consent first, scope capture to the target window handle/PID or explicit device/simulator ID, and never use full-screen desktop capture.
---

# Document Runtime Screenshots

## Overview

Use this skill as a documentation screenshot workflow. Its job is to capture the real running application, save durable image assets inside the project, and insert Markdown image references without exposing private desktop, browser, or device content.

## Privacy Gate

For desktop or mobile projects, ask the user for explicit consent before taking any screenshot unless the current user message already grants consent for the exact target app/device and screenshot action.

Before capturing, identify the exact capture target:
- Desktop: application name, PID, window title, and window handle/window ID.
- Mobile: Android serial number, iOS simulator UDID, or explicit device ID.
- Web: controlled browser page URL and route.

Never use host full-screen screenshots, clipboard screenshots, display-wide screenshots, broad monitor region captures, PrintScreen, or `screencapture -c`. If the available method captures more than the target app, browser page, or test device, stop and ask for a safer target-specific method.

If sensitive content is visible or likely to be visible, do not capture it. Ask the user to switch to a test account, fixture data, empty state, sanitized demo state, or a local mock dataset first.

## Workflow

1. Classify the project surface: web, desktop, mobile, Storybook/component preview, static docs, or not runnable.
2. Inspect local project files to find the run command, port, target routes, and existing screenshot/document asset conventions. See `references/run-command-discovery.md` when command discovery is unclear.
3. Start or reuse the local app. Prefer existing dev/preview scripts and wait for a concrete health signal before capturing.
4. Plan a small screenshot set that serves the document. Use fewer high-value images instead of covering every screen.
5. Capture with the safest scoped method:
   - Web: prefer the Codex Browser plugin when available. For repeatable batch captures, use `scripts/capture-web-screenshots.mjs`.
   - Desktop on Windows: use `scripts/capture-windows-window.ps1` with a specific HWND/PID/title and `-ConfirmedTarget`.
   - Desktop on macOS: use `scripts/capture-macos-window.sh` with a specific window ID and `--confirmed-target`.
   - Android: use `scripts/capture-android-device.py` with `--serial` and `--confirmed-target`.
   - iOS simulator: use `scripts/capture-ios-simulator.py` with `--udid` and `--confirmed-target`.
6. Save images in the repo. Prefer an existing docs asset directory; otherwise use `docs/assets/screenshots/`.
7. Insert or update Markdown image references. Use `scripts/insert-markdown-images.py` for deterministic marker-block updates.
8. Verify the result: files exist, Markdown paths resolve from the document location, screenshots are non-empty, and no private content is visible.

## Capture Planning

Choose screenshots that document product value or user workflow:
- Overview/home screen after the app has loaded.
- One primary workflow state, such as a dashboard with demo data.
- One result/success/detail state if it helps the reader understand the feature.
- Responsive variants only when the documentation talks about responsive behavior.

Use stable viewport sizes:
- Desktop web: `1280x720` or the app's existing default.
- Mobile web: `390x844` or the target design breakpoint.
- Avoid resizing just to make the screenshot prettier unless the document needs a breakpoint-specific image.

Prefer test data that looks realistic but is not real. If production-like values appear, redact or replace them before capture.

## Web Screenshot Script

Use `scripts/capture-web-screenshots.mjs` when a repeatable batch capture is useful.

Example manifest:

```json
{
  "baseUrl": "http://localhost:3000",
  "outDir": "docs/assets/screenshots",
  "defaults": {
    "viewport": { "width": 1280, "height": 720 },
    "fullPage": false,
    "waitUntil": "networkidle",
    "timeoutMs": 30000
  },
  "shots": [
    {
      "name": "dashboard-overview",
      "path": "/",
      "alt": "Dashboard overview",
      "waitFor": "main",
      "redactSelectors": ["[data-sensitive]", ".token", ".email"]
    }
  ]
}
```

Run:

```bash
node C:/Users/leo/.codex/skills/document-runtime-screenshots/scripts/capture-web-screenshots.mjs --manifest screenshot-manifest.json
```

The script writes image files and a `screenshots-manifest.json` result that can be passed to the Markdown insertion script.

## Markdown Insertion

Use relative paths from the Markdown file to the image. Keep generated screenshots in a replaceable marker block so future updates do not duplicate content:

```md
<!-- runtime-screenshots:start -->
## Screenshots

![Dashboard overview](docs/assets/screenshots/dashboard-overview.png)

<!-- runtime-screenshots:end -->
```

Run:

```bash
python C:/Users/leo/.codex/skills/document-runtime-screenshots/scripts/insert-markdown-images.py README.md --manifest docs/assets/screenshots/screenshots-manifest.json --position after-h1
```

For path conventions and alt text guidance, see `references/markdown-embedding.md`.

## Desktop And Mobile Safety

When the target is not a browser page, read `references/desktop-mobile-capture.md` before capture. The desktop and mobile helper scripts intentionally refuse to capture without explicit target IDs and a confirmation flag.

Do not work around these refusals. If the target cannot be uniquely identified, tell the user what is missing and ask them to choose the exact window/device.

## Verification Checklist

Before finishing:
- Confirm every referenced screenshot exists on disk.
- Confirm every Markdown path resolves from the document's directory.
- Open or inspect each image enough to ensure it is not blank.
- Confirm no real tokens, credentials, emails, private tabs, unrelated windows, or personal desktop content are visible.
- Mention any screenshot that was skipped because the target was unsafe, ambiguous, or not runnable.
