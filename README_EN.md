**English** | **[简体中文](README.md)**

# 📸 document-runtime-screenshots — Runtime Screenshot Skill for Documentation

<p align="center">
  <img alt="Platform" src="https://img.shields.io/badge/Platform-Windows%20%7C%20macOS%20%7C%20Linux%20%7C%20Android%20%7C%20iOS-green">
  <img alt="Web Automation" src="https://img.shields.io/badge/Web-Playwright-blue">
  <img alt="Privacy First" src="https://img.shields.io/badge/Privacy-First-orange">
  <img alt="License" src="https://img.shields.io/badge/License-Apache%202.0-orange">
</p>

> Let AI automatically capture real application screenshots while writing documentation — embed them into READMEs, tutorials, and release notes in one click

document-runtime-screenshots is a Claude Code / Codex Skill. Place this directory into your AI tool's skill directory, and when the AI writes documentation for your project, it will automatically read this skill's instructions to complete the full pipeline: discover the project's run command → launch the app → capture runtime screenshots → embed them into Markdown docs. It supports five platforms — Web apps (Playwright), Windows / macOS desktop windows, Android devices, and iOS simulators — with strict built-in privacy protection.

<br/>

## ✨ Core Features

- **🌐 Web Automation Screenshots** — Playwright-powered browser screenshots supporting chromium / firefox / webkit / Edge; capture full pages or specific elements
- **🖥️ Windows Desktop Screenshots** — Capture a single window by HWND / PID / title via Win32 `PrintWindow` API
- **🍎 macOS Desktop Screenshots** — Capture a single window by Window ID via `screencapture -l`
- **📱 Android Device Screenshots** — Capture a specific device or emulator by serial via `adb`
- **📲 iOS Simulator Screenshots** — Capture a specific simulator by UDID via `xcrun simctl`
- **🛡️ Privacy-First Design** — All desktop / mobile scripts require explicit target identification and user confirmation; full-screen capture is never allowed
- **✏️ Sensitive Content Redaction** — CSS-selector-level redaction for sensitive elements (tokens, emails, API keys, etc.) in Web screenshots
- **📝 Markdown Auto-Embed** — Automatic screenshot insertion and update via `<!-- runtime-screenshots:start/end -->` marker blocks
- **📦 Batch Screenshot Manifests** — JSON manifest-driven batch capture: configure once, capture multiple pages / states
- **📋 Result Manifest Generation** — Auto-generated `screenshots-manifest.json` metadata for downstream processing
- **📐 Precise Viewport Control** — Custom viewport sizes for desktop and mobile responsive screenshot needs
- **🔍 Screenshot Integrity Check** — Automatic file-size validation (≥ 1024 bytes) to prevent blank or corrupt captures

<br/>

## 🚀 Installation

This project is a **Skill**, not a standalone application. Place the entire directory into your AI tool's skill directory, and the AI will invoke it automatically when screenshots are needed.

### Claude Code Installation

```bash
# Copy this skill to Claude Code's skill directory
cp -r document-runtime-screenshots ~/.claude/skills/document-runtime-screenshots
```

### OpenAI Codex Installation

```bash
# Copy this skill to Codex's skill directory
cp -r document-runtime-screenshots ~/.codex/skills/document-runtime-screenshots
```

### Prerequisites

When executing screenshots, the AI will check the following dependencies based on the target project type:

| Dependency | Purpose | When Needed |
|------------|---------|-------------|
| **Node.js** (ESM support) | Run Web screenshot script | Web project screenshots |
| **Playwright** | Browser automation engine | Web project screenshots, must be installed in the target project |
| **Python 3.6+** | Run insertion and mobile scripts | All projects |
| **adb** | Android device communication | Android project screenshots |
| **xcrun** (Xcode CLI Tools) | iOS simulator communication | iOS project screenshots |

> **Note**: The AI checks and prompts for dependency installation on-demand at runtime. No need to pre-install everything.

<br/>

## 🛠️ How It Works

Once installed, when you ask the AI to add screenshots to your project docs, it automatically executes:

```
User request: "Add app screenshots to the README"
    ↓
AI reads SKILL.md → understands the screenshot workflow
    ↓
1. Classify project type (Web / Desktop / Mobile)
    ↓
2. Discover the project's run command (npm run dev / manage.py, etc.)
    ↓
3. Start or reuse the local app → wait for health signal
    ↓
4. Plan screenshot set (which pages / states are most valuable)
    ↓
5. Call the platform-specific capture script
    ↓
6. Save screenshots to docs/assets/screenshots/
    ↓
7. Auto-insert into Markdown document (marker-block management)
    ↓
8. Verify: files exist, paths resolve, no privacy leaks
```

<br/>

## 📄 Screenshot Configuration (Web Screenshot Manifest)

Web screenshots are driven by a JSON manifest that defines target URLs, default parameters, and the screenshot list. The AI generates this configuration automatically based on the project.

```json
{
  "baseUrl": "http://localhost:3000",
  "outDir": "docs/assets/screenshots",
  "browser": "chromium",
  "headless": true,
  "resultFile": "screenshots-manifest.json",
  "defaults": {
    "viewport": { "width": 1280, "height": 720 },
    "fullPage": false,
    "waitUntil": "networkidle",
    "timeoutMs": 30000,
    "deviceScaleFactor": 1,
    "redactSelectors": ["[data-sensitive]", ".token"]
  },
  "shots": [
    {
      "name": "dashboard-overview",
      "path": "/",
      "alt": "Dashboard overview with project health metrics",
      "waitFor": "main",
      "redactSelectors": [".email", "[data-private]"]
    },
    {
      "name": "settings-page",
      "path": "/settings",
      "alt": "Application settings page",
      "clipSelector": ".settings-panel",
      "viewport": { "width": 390, "height": 844 }
    }
  ]
}
```

### Top-Level Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `baseUrl` | string | Yes | Base URL of the running application |
| `outDir` | string | No | Output directory, defaults to `docs/assets/screenshots` |
| `browser` | string | No | Browser engine: `chromium` / `firefox` / `webkit`, defaults to `chromium` |
| `channel` | string | No | Browser channel, e.g. `msedge` |
| `headless` | boolean | No | Run in headless mode, defaults to `true` |
| `resultFile` | string | No | Result manifest filename, defaults to `screenshots-manifest.json` |
| `defaults` | object | No | Default parameters applied to all shots |
| `shots` | array | Yes | Screenshot list |

### Shots Element Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | Yes | Screenshot name (used as filename slug) |
| `path` | string | Yes | Relative path or full URL |
| `alt` | string | No | Markdown alt text |
| `caption` | string | No | Image caption text |
| `waitFor` | string | No | CSS selector to wait for |
| `waitForState` | string | No | Wait state, defaults to `visible` |
| `waitMs` | number | No | Additional fixed wait time (milliseconds) |
| `clipSelector` | string | No | CSS selector for element-level screenshot |
| `fullPage` | boolean | No | Capture full page, defaults to `false` |
| `viewport` | object | No | Custom viewport dimensions |
| `redactSelectors` | array | No | Additional sensitive content redaction selectors |
| `fileName` | string | No | Custom output filename |

<br/>

## 📊 Usage Examples

### What the AI Does Automatically

When you say "add app screenshots to the README", the AI completes all steps automatically:

**1. Web Application Screenshots**

```bash
# AI discovers the run command and starts the app
npm run dev &

# AI generates the manifest and captures screenshots
node ~/.codex/skills/document-runtime-screenshots/scripts/capture-web-screenshots.mjs \
  --manifest screenshot-manifest.json

# AI embeds screenshots into the document
python ~/.codex/skills/document-runtime-screenshots/scripts/insert-markdown-images.py README.md \
  --manifest docs/assets/screenshots/screenshots-manifest.json \
  --position after-h1
```

**2. Desktop Application Screenshots (Windows)**

```bash
# AI lists windows, confirms the target, then captures
powershell -ExecutionPolicy Bypass -File ~/.codex/skills/document-runtime-screenshots/scripts/capture-windows-window.ps1 -List

powershell -ExecutionPolicy Bypass -File ~/.codex/skills/document-runtime-screenshots/scripts/capture-windows-window.ps1 \
  -Hwnd 0x5B0C68 -Out docs/assets/screenshots/main-window.png -ConfirmedTarget
```

**3. Screenshots with Privacy Redaction**

The AI automatically configures `redactSelectors` in the manifest to mask sensitive elements:

```json
{
  "defaults": {
    "redactSelectors": ["[data-sensitive]", ".api-key", ".token"]
  },
  "shots": [
    {
      "name": "profile-page",
      "path": "/profile",
      "alt": "User profile page",
      "redactSelectors": [".email", ".phone", "[data-private]"]
    }
  ]
}
```

### Result in Your Documentation

After the AI finishes, your document will contain marker-block-managed screenshots:

```markdown
<!-- runtime-screenshots:start -->
## Screenshots

![Dashboard overview with project health metrics](docs/assets/screenshots/dashboard-overview.png)

<!-- runtime-screenshots:end -->
```

When you request screenshots again, the marker block is replaced rather than appended — no duplicates.

<br/>

## 🔧 Technical Details

### Web Screenshot Engine

- **Playwright-driven** — supports chromium, firefox, and webkit engines; switchable to Edge and other channels
- **Smart wait strategy** — `waitUntil: "networkidle"` + CSS selector wait + optional fixed delay for triple-guaranteed page readiness
- **Element-level capture** — `clipSelector` captures a specific page element instead of the full viewport
- **Privacy redaction layer** — DOM-injected overlay (z-index: 2147483647) covers sensitive selectors with gray rectangles
- **Dynamic Playwright resolution** — supports pnpm `.pnpm` directory layout; auto-discovers Playwright in the project

### Desktop Screenshot Engine

| Platform | Technique | Scope |
|----------|-----------|-------|
| **Windows** | Win32 `PrintWindow` API (flag=2) | Specific HWND window |
| **macOS** | `screencapture -l <window_id>` | Specific Window ID |

### Mobile Screenshot Engine

| Platform | Technique | Scope |
|----------|-----------|-------|
| **Android** | `adb -s SERIAL exec-out screencap -p` | Specific device serial |
| **iOS** | `xcrun simctl io UDID screenshot` | Specific simulator UDID |

### Markdown Insertion Engine

- **Marker-block management** — `<!-- runtime-screenshots:start/end -->` blocks enable idempotent updates; re-runs never produce duplicates
- **Smart path calculation** — automatically computes relative paths from the Markdown file to the image, supporting nested directory structures
- **Flexible insertion position** — supports `after-h1` (after the first H1 heading) and `end` (end of file)

### Common Traits

- **Safety refusal mechanism** — all desktop / mobile scripts require `--confirmed-target` / `-ConfirmedTarget` flags and refuse to fall back to full-screen capture
- **File integrity validation** — all scripts check that screenshot files are ≥ 1024 bytes to prevent blank captures
- **Cross-platform compatibility** — Node.js (Web), PowerShell (Windows), Bash (macOS), Python (Android / iOS / Markdown)
- **Zero intrusion** — exists as an independent skill directory; does not modify any files in the target project

<br/>

## 📌 Important Notes

### Web Screenshots

- **Playwright installation** — the target project must have Playwright installed (`npm install playwright`), or the `NODE_PATH` environment variable must point to a directory containing it
- **Browser installation** — first-time use requires running `npx playwright install chromium` (or the corresponding engine)
- **Viewport recommendations** — desktop: `1280x720`, mobile: `390x844`

### Desktop Screenshots

- **User confirmation required** — all desktop screenshot scripts enforce explicit target identification and `--confirmed-target` flags; automatic fallback to full-screen capture is never allowed
- **Windows** — some system windows may require administrator privileges
- **macOS** — may need to grant permission in "System Settings > Privacy & Security > Screen Recording"

### Mobile Screenshots

- **Android** — requires `adb` installed and the device / emulator connected
- **iOS** — requires Xcode Command Line Tools and a running simulator
- **Test devices only** — always use test devices or simulators; never connect production devices

### General

- **Use test data first** — prefer test data or demo data for screenshots; avoid capturing screens with real user information
- **Sensitive content check** — verify screenshots don't contain API keys, tokens, emails, phone numbers, or other sensitive information before sharing
- **File storage location** — defaults to `docs/assets/screenshots/`; prefer the project's existing docs asset directory if one exists

<br/>

## ⚠️ Disclaimer

**Please read and agree to the following terms before using this Skill:**

1. **Legal use only** — use only on systems and devices you have authorized access to
2. **Privacy protection** — screenshots may contain sensitive information; review carefully before sharing
3. **Test data first** — use test accounts, fixture data, or demo data for screenshots; avoid capturing real user data
4. **Data safety** — this Skill does not collect or transmit any user data; screenshots are saved locally only
5. **Use at your own risk** — any issues arising from the use of this Skill are the user's sole responsibility
6. **Desktop screenshot caution** — desktop captures may include content from other visible windows; ensure no sensitive content is visible outside the target window

<br/>

## 🤝 Contributing

Issues and Pull Requests are welcome to improve this project!

Licensed under the [Apache License 2.0](LICENSE).

---

**Give every document real, live screenshots** — automate your documentation screenshot workflow 📸
