# Markdown Embedding

Use this reference when inserting screenshots into README files or docs.

## Asset Location

Prefer the repository's existing image convention. If none exists, use:

```text
docs/assets/screenshots/
```

Keep filenames stable and descriptive:

```text
dashboard-overview.png
mobile-checkout-success.png
settings-empty-state.png
```

## Paths

Use relative paths from the Markdown file to the image:

```md
![Dashboard overview](docs/assets/screenshots/dashboard-overview.png)
```

If the Markdown file is nested, adjust paths from that document's directory:

```md
![Dashboard overview](../assets/screenshots/dashboard-overview.png)
```

## Marker Blocks

Use a marker block when screenshots are generated or may be refreshed:

```md
<!-- runtime-screenshots:start -->
## Screenshots

![Dashboard overview](docs/assets/screenshots/dashboard-overview.png)

<!-- runtime-screenshots:end -->
```

Replace the block on subsequent runs. Do not duplicate screenshot sections.

## Alt Text

Alt text should describe the UI state, not say "screenshot":

Good:

```md
![Dashboard overview with project health metrics](docs/assets/screenshots/dashboard-overview.png)
```

Less useful:

```md
![Screenshot](docs/assets/screenshots/dashboard-overview.png)
```
