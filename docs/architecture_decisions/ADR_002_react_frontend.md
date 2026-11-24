# ADR 0002 — React Production Frontend with Streamlit Internal Inspection Harness

- **Status**: Accepted
- **Decision Owner**: Project Architect / Decision D5
- **Date**: 2026-11-24

## Context
Earlier reference documents and ADR 0001 suggested a Python-only application foundation with Streamlit as the primary user interface. However, the V2 Prompt Series (V2-00 through V2-16) and modern deployment targets specify a decoupled, responsive, offline-capable Progressive Web Application (PWA) built with TypeScript, React 18, and Vite. Field operations in rural Rajasthan require touch-first mobile layouts, canvas/SVG plant stake-out visualizations, fast offline caching of farm states, and strict role-based view separation (Farm Coach vs. Agronomist vs. Landowner).

## Decision
1. **Production UI**: The production frontend is implemented in `frontend/` using **React 18 + Vite + TypeScript**. It communicates with the Python backend solely via the OpenAPI / FastAPI REST contracts and Server-Sent Events / WebSockets.
2. **Internal Demo Harness**: The existing Streamlit interface (`farm_twin/ui/demo_app.py`) is retained strictly as an internal scientific inspection harness and rapid diagnostic testbed for researchers. It is not shipped to end users or pilot farmers.
3. **Contracts**: TypeScript types are generated or mirrored from FastAPI Pydantic models to ensure compile-time contract safety between the Python digital twin kernel and the React user experience.

## Consequences
- **Positive**: High responsiveness, mobile touch gestures, offline stake-out caching, and modern UX suitable for vernacular Farm Coach flows.
- **Positive**: Clear boundary between pure Python scientific kernels / optimization engines and UI state.
- **Negative**: Requires Node.js build toolchain for production bundle compilation.
- **Mitigation**: Pure Python mock/demo mode remains functional for standalone scientific model testing.
