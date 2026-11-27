# `frontend`

React + Vite + TypeScript production UI for Farm Digital Twin (with Playwright e2e & a11y suite).

## Prerequisites
- Node.js 20+ (`pnpm` or `npm`)

## Commands
```powershell
cd frontend
pnpm install
pnpm run build
pnpm exec playwright test
```

## Status
- `dist/` and `RESULT.md` are present in the repository.
- Live `npm/pnpm run build` and `playwright test` on this Windows host are **NOT RUN** (Node.js not installed in PATH).
