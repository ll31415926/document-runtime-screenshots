#!/usr/bin/env node
import { mkdir, readFile, readdir, stat, writeFile } from "node:fs/promises";
import { createRequire } from "node:module";
import path from "node:path";
import { pathToFileURL } from "node:url";

function usage() {
  return `Usage:
  node capture-web-screenshots.mjs --manifest screenshot-manifest.json [--base-url http://localhost:3000] [--out-dir docs/assets/screenshots]
  node capture-web-screenshots.mjs --manifest screenshot-manifest.json --channel msedge

Manifest shape:
  {
    "baseUrl": "http://localhost:3000",
    "outDir": "docs/assets/screenshots",
    "defaults": {
      "viewport": { "width": 1280, "height": 720 },
      "fullPage": false,
      "waitUntil": "networkidle",
      "timeoutMs": 30000
    },
    "channel": "msedge",
    "shots": [
      {
        "name": "home-desktop",
        "path": "/",
        "alt": "Home screen",
        "waitFor": "main",
        "redactSelectors": ["[data-sensitive]", ".token"]
      }
    ]
  }`;
}

function parseArgs(argv) {
  const args = {};
  for (let i = 0; i < argv.length; i += 1) {
    const item = argv[i];
    if (item === "--help" || item === "-h") {
      args.help = true;
      continue;
    }
    if (!item.startsWith("--")) {
      throw new Error(`Unexpected argument: ${item}`);
    }
    const key = item.slice(2);
    const value = argv[i + 1];
    if (!value || value.startsWith("--")) {
      throw new Error(`Missing value for --${key}`);
    }
    args[key] = value;
    i += 1;
  }
  return args;
}

function asSlug(value) {
  return String(value || "screenshot")
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9._-]+/g, "-")
    .replace(/^-+|-+$/g, "") || "screenshot";
}

function normalizeRel(filePath) {
  return filePath.replace(/\\/g, "/");
}

function buildUrl(baseUrl, shot) {
  const raw = shot.url || shot.path || "/";
  if (/^https?:\/\//i.test(raw) || raw.startsWith("file:")) {
    return raw;
  }
  if (!baseUrl) {
    throw new Error(`Shot "${shot.name}" uses a relative path but no baseUrl was provided.`);
  }
  return new URL(raw, baseUrl).toString();
}

async function importPlaywright() {
  const require = createRequire(import.meta.url);
  const moduleRoots = [
    path.join(process.cwd(), "node_modules"),
    process.cwd(),
    ...String(process.env.NODE_PATH || "")
      .split(path.delimiter)
      .filter(Boolean),
  ];
  const searchPaths = [...new Set(moduleRoots)];

  for (const root of moduleRoots) {
    const pnpmDir = path.join(root, ".pnpm");
    try {
      const entries = await readdir(pnpmDir, { withFileTypes: true });
      for (const entry of entries) {
        if (entry.isDirectory() && /^playwright@/.test(entry.name)) {
          searchPaths.push(path.join(pnpmDir, entry.name, "node_modules"));
        }
      }
    } catch {
      // Not a pnpm layout. Keep trying ordinary Node resolution paths.
    }
  }

  let lastError = null;
  for (const candidate of [...new Set(searchPaths)]) {
    try {
      const resolved = require.resolve("playwright", { paths: [candidate] });
      return require(resolved);
    } catch (error) {
      lastError = error;
    }
  }

  const message = lastError instanceof Error ? lastError.message : String(lastError || "not found");
  throw new Error(
    `Unable to import Playwright. Install it in the project, set NODE_PATH to a node_modules directory that contains playwright, or use the Codex Browser plugin for manual capture. Import error: ${message}`,
  );
}

async function applyRedactions(page, selectors) {
  const cleanSelectors = (selectors || []).filter((selector) => typeof selector === "string" && selector.trim());
  if (cleanSelectors.length === 0) {
    return;
  }
  await page.evaluate((items) => {
    const root = document.createElement("div");
    root.setAttribute("data-runtime-screenshot-redactions", "true");
    Object.assign(root.style, {
      inset: "0",
      pointerEvents: "none",
      position: "absolute",
      zIndex: "2147483647",
    });
    document.body.appendChild(root);

    for (const selector of items) {
      let elements = [];
      try {
        elements = Array.from(document.querySelectorAll(selector));
      } catch {
        continue;
      }
      for (const element of elements) {
        const rect = element.getBoundingClientRect();
        if (rect.width <= 0 || rect.height <= 0) {
          continue;
        }
        const overlay = document.createElement("div");
        Object.assign(overlay.style, {
          background: "#d9dde3",
          border: "1px solid #aeb4bd",
          boxSizing: "border-box",
          height: `${rect.height}px`,
          left: `${rect.left + window.scrollX}px`,
          position: "absolute",
          top: `${rect.top + window.scrollY}px`,
          width: `${rect.width}px`,
        });
        root.appendChild(overlay);
      }
    }
  }, cleanSelectors);
}

async function capture() {
  const args = parseArgs(process.argv.slice(2));
  if (args.help) {
    console.log(usage());
    return;
  }

  if (!args.manifest) {
    throw new Error("Missing --manifest.\n" + usage());
  }

  const cwd = process.cwd();
  const manifestPath = path.resolve(cwd, args.manifest);
  const manifest = JSON.parse(await readFile(manifestPath, "utf8"));
  const defaults = manifest.defaults || {};
  const baseUrl = args["base-url"] || manifest.baseUrl;
  const outDir = path.resolve(cwd, args["out-dir"] || manifest.outDir || "docs/assets/screenshots");
  const resultPath = path.resolve(outDir, manifest.resultFile || "screenshots-manifest.json");
  const shots = Array.isArray(manifest.shots) ? manifest.shots : [];

  if (shots.length === 0) {
    throw new Error("Manifest must contain a non-empty shots array.");
  }

  await mkdir(outDir, { recursive: true });

  const playwright = await importPlaywright();
  const browserName = manifest.browser || "chromium";
  const browserType = playwright[browserName];
  if (!browserType) {
    throw new Error(`Unsupported browser "${browserName}". Use chromium, firefox, or webkit.`);
  }

  const launchOptions = { headless: manifest.headless !== false };
  const channel = args.channel || manifest.channel;
  if (channel) {
    launchOptions.channel = channel;
  }
  if (args["executable-path"] || manifest.executablePath) {
    launchOptions.executablePath = args["executable-path"] || manifest.executablePath;
  }

  const browser = await browserType.launch(launchOptions);
  const context = await browser.newContext({
    viewport: defaults.viewport || { width: 1280, height: 720 },
    deviceScaleFactor: defaults.deviceScaleFactor || 1,
  });

  const images = [];
  try {
    for (const shot of shots) {
      if (!shot || typeof shot !== "object") {
        throw new Error("Each shot must be an object.");
      }
      const name = asSlug(shot.name);
      const fileName = shot.fileName || `${name}.png`;
      const outFile = path.resolve(outDir, fileName);
      const page = await context.newPage();
      const viewport = shot.viewport || defaults.viewport;
      if (viewport) {
        await page.setViewportSize(viewport);
      }

      const targetUrl = buildUrl(baseUrl, shot);
      await page.goto(targetUrl, {
        waitUntil: shot.waitUntil || defaults.waitUntil || "networkidle",
        timeout: shot.timeoutMs || defaults.timeoutMs || 30000,
      });

      if (shot.waitFor) {
        await page.waitForSelector(shot.waitFor, {
          state: shot.waitForState || "visible",
          timeout: shot.timeoutMs || defaults.timeoutMs || 30000,
        });
      }

      if (Number.isFinite(shot.waitMs) && shot.waitMs > 0) {
        await page.waitForTimeout(shot.waitMs);
      }

      await applyRedactions(page, [
        ...(defaults.redactSelectors || []),
        ...(shot.redactSelectors || []),
      ]);

      if (shot.clipSelector) {
        const locator = page.locator(shot.clipSelector).first();
        await locator.waitFor({ state: "visible", timeout: shot.timeoutMs || defaults.timeoutMs || 30000 });
        await locator.screenshot({ path: outFile });
      } else {
        await page.screenshot({
          path: outFile,
          fullPage: shot.fullPage ?? defaults.fullPage ?? false,
        });
      }

      const fileStat = await stat(outFile);
      if (fileStat.size < 1024) {
        throw new Error(`Screenshot "${outFile}" is suspiciously small (${fileStat.size} bytes).`);
      }

      images.push({
        name,
        alt: shot.alt || shot.title || name.replace(/-/g, " "),
        caption: shot.caption || "",
        file: normalizeRel(outFile),
        path: normalizeRel(path.relative(cwd, outFile)),
        url: targetUrl,
        viewport: viewport || null,
        fullPage: Boolean(shot.fullPage ?? defaults.fullPage ?? false),
      });

      await page.close();
    }
  } finally {
    await context.close();
    await browser.close();
  }

  const result = {
    generatedBy: "document-runtime-screenshots",
    generatedAt: new Date().toISOString(),
    manifest: normalizeRel(path.relative(cwd, manifestPath)),
    baseUrl,
    outDir: normalizeRel(path.relative(cwd, outDir)),
    images,
  };
  await writeFile(resultPath, JSON.stringify(result, null, 2) + "\n", "utf8");
  console.log(`Captured ${images.length} screenshot(s).`);
  console.log(`Result manifest: ${pathToFileURL(resultPath).href}`);
}

capture().catch((error) => {
  console.error(error instanceof Error ? error.message : String(error));
  process.exit(1);
});
