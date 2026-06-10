# Run Command Discovery

Use this reference when a project must be started before screenshots can be taken.

## Discovery Order

1. Read project instructions first: `README.md`, `AGENTS.md`, `CONTRIBUTING.md`, docs, and package manager files.
2. For JavaScript projects, inspect `package.json` scripts and framework config. Prefer `dev`, `start`, `preview`, or `storybook` scripts already present.
3. For Python web projects, inspect `pyproject.toml`, `requirements.txt`, `manage.py`, `app.py`, `wsgi.py`, and `asgi.py`.
4. For desktop projects, inspect platform-specific launcher instructions and build outputs.
5. For mobile projects, inspect emulator/simulator run instructions and use test devices only.

## Server Handling

- Reuse an existing dev server if the correct URL is already running.
- If starting a new process, keep its command and port in your notes so it can be stopped or reported.
- Wait for a concrete readiness signal: HTTP 200, framework ready text, visible page content, or a known health endpoint.
- Avoid running destructive setup commands, migrations, seed resets, or production deployments for screenshot capture.

## Common Commands

Prefer the repository's own commands over these guesses:

```bash
npm run dev
npm run preview
pnpm dev
yarn dev
npm run storybook
python manage.py runserver
python -m streamlit run app.py
```

If dependencies are missing, report what is missing rather than inventing a different app state.
