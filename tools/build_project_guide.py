"""Build the repository-grounded A-to-Z Farm Twin guide PDF."""
from __future__ import annotations

import ast
import re
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    BaseDocTemplate, Flowable, Frame, PageBreak, PageTemplate, Paragraph, Spacer,
    KeepTogether,
)
from reportlab.platypus.tableofcontents import TableOfContents


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "pdf" / "FarmTwin_A_to_Z_Project_Guide.pdf"
INK = colors.HexColor("#193a32")
GREEN = colors.HexColor("#2c7864")
PALE = colors.HexColor("#eaf2eb")
SAND = colors.HexColor("#f6f0e2")
GOLD = colors.HexColor("#c08c2c")
GRAY = colors.HexColor("#5d6b65")
LINE = colors.HexColor("#d8e1d9")


def clean(value: str) -> str:
    value = value.replace("\u2011", "-").replace("\u2013", "-").replace("\u2014", "-")
    value = value.replace("\u2212", "-").replace("\u00a0", " ").replace("\u00b7", " / ")
    value = value.replace("\u03b8", "theta").replace("\u03c6", "phi").replace("\u03b1", "alpha")
    value = value.replace("\u03b2", "beta").replace("\u03b4", "delta").replace("\u03c1", "rho")
    value = value.replace("\u2264", "<=").replace("\u2265", ">=").replace("\u2248", "about")
    value = value.replace("\u00d7", " x ").replace("\u2192", " -> ").replace("\u00b2", "^2")
    value = value.replace("\u00b3", "^3").replace("\u00b0", " deg ")
    return value


def P(text: str, style="Bodyx") -> Paragraph:
    return Paragraph(escape(clean(text)).replace("\n", "<br/>"), STYLES[style])


def rich(text: str, style="BodyText") -> Paragraph:
    return Paragraph(clean(text), STYLES[style])


class ArchitectureDiagram(Flowable):
    def __init__(self, title: str, boxes: list[tuple[str, str]], width=170 * mm, height=105 * mm):
        super().__init__()
        self.title, self.boxes, self.width, self.height = title, boxes, width, height

    def draw(self):
        c = self.canv
        c.setFillColor(INK)
        c.setFont("Helvetica-Bold", 12)
        c.drawString(0, self.height - 10, clean(self.title))
        n = len(self.boxes)
        if n <= 5:
            positions = [(self.width / 2, self.height - 34 - i * 16 * mm) for i in range(n)]
        else:
            positions = []
            rows = (n + 2) // 3
            for i in range(n):
                col, row = i % 3, i // 3
                positions.append((self.width * (col + .5) / 3, self.height - 35 - row * (self.height - 55) / max(1, rows - 1)))
        bw, bh = (min(120 * mm, self.width * .68), 12 * mm) if n <= 5 else (self.width / 3 - 8 * mm, 18 * mm)
        for i, ((title, subtitle), (x, y)) in enumerate(zip(self.boxes, positions)):
            if n <= 5 and i < n - 1:
                nx, ny = positions[i + 1]
                c.setStrokeColor(GOLD)
                c.setLineWidth(1.5)
                c.line(x, y - bh / 2 - 1, nx, ny + bh / 2 + 1)
                c.line(nx, ny + bh / 2 + 1, nx - 3, ny + bh / 2 + 5)
                c.line(nx, ny + bh / 2 + 1, nx + 3, ny + bh / 2 + 5)
            c.setFillColor(PALE if i % 2 == 0 else SAND)
            c.setStrokeColor(GREEN)
            c.roundRect(x - bw / 2, y - bh / 2, bw, bh, 5, fill=1, stroke=1)
            c.setFillColor(INK)
            c.setFont("Helvetica-Bold", 8 if n > 5 else 9)
            c.drawCentredString(x, y + 2, clean(title)[:42])
            c.setFillColor(GRAY)
            c.setFont("Helvetica", 6.5 if n > 5 else 7)
            c.drawCentredString(x, y - 5, clean(subtitle)[:58])
        if n > 5:
            c.setFillColor(GRAY)
            c.setFont("Helvetica-Oblique", 6.5)
            c.drawString(2, 3, "Capability inventory; see accompanying text for actual relationships.")


class DomainClassDiagram(Flowable):
    """Simplified UML-like domain relationship diagram."""
    def __init__(self, width=170 * mm, height=112 * mm):
        super().__init__()
        self.width, self.height = width, height

    def draw(self):
        c = self.canv
        c.setFillColor(INK)
        c.setFont("Helvetica-Bold", 11)
        c.drawString(0, self.height - 9, "Core lifecycle classes (simplified)")
        nodes = {
            "Property": (85 * mm, 90 * mm, "id, name, reference point"),
            "Plot": (85 * mm, 68 * mm, "id, property_id, polygon, area"),
            "FarmState": (30 * mm, 42 * mm, "date, soil, water, crop"),
            "SimulationRun": (85 * mm, 42 * mm, "model, inputs, outputs, hashes"),
            "Observation": (140 * mm, 42 * mm, "time, variable, value, provenance"),
            "Recommendation": (30 * mm, 17 * mm, "option, evidence, status"),
            "Approval": (85 * mm, 17 * mm, "actor, decision, timestamp"),
            "Outcome": (140 * mm, 17 * mm, "observed result, provenance"),
        }
        edges = [("Property", "Plot", "1 : many"), ("Plot", "FarmState", "state history"),
                 ("Plot", "SimulationRun", "input state"), ("Plot", "Observation", "append-only"),
                 ("FarmState", "SimulationRun", "input"),
                 ("SimulationRun", "Recommendation", "candidate evidence"),
                 ("Recommendation", "Approval", "human gate"), ("Approval", "Outcome", "follow-up"),
                 ("Observation", "Outcome", "may support")]
        for source, target, label in edges:
            x1, y1, _ = nodes[source]
            x2, y2, _ = nodes[target]
            c.setStrokeColor(GOLD)
            c.setLineWidth(.8)
            c.line(x1, y1 - 7 * mm, x2, y2 + 7 * mm)
            c.setFillColor(GRAY)
            c.setFont("Helvetica", 5.5)
            c.drawCentredString((x1 + x2) / 2, (y1 + y2) / 2, clean(label))
        bw, bh = 43 * mm, 15 * mm
        for name, (x, y, attr) in nodes.items():
            c.setFillColor(PALE if name not in {"Observation", "Outcome"} else SAND)
            c.setStrokeColor(GREEN)
            c.roundRect(x - bw / 2, y - bh / 2, bw, bh, 3, fill=1, stroke=1)
            c.setFillColor(INK)
            c.setFont("Helvetica-Bold", 7)
            c.drawCentredString(x, y + 2, clean(name))
            c.setFillColor(GRAY)
            c.setFont("Helvetica", 5.2)
            c.drawCentredString(x, y - 4, clean(attr)[:44])
        c.setFillColor(GRAY)
        c.setFont("Helvetica-Oblique", 6)
        c.drawString(1, 1, "Conceptual relationships; inspect ORM/domain models for exact keys and cascades.")


class GuideDoc(BaseDocTemplate):
    def __init__(self, filename, **kwargs):
        super().__init__(filename, **kwargs)
        frame = Frame(19 * mm, 18 * mm, A4[0] - 38 * mm, A4[1] - 37 * mm, id="normal", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
        self.addPageTemplates([PageTemplate(id="main", frames=frame, onPage=self.paint_page)])

    def paint_page(self, canvas, doc):
        canvas.saveState()
        canvas.setStrokeColor(LINE)
        canvas.setLineWidth(.5)
        canvas.line(19 * mm, 15 * mm, A4[0] - 19 * mm, 15 * mm)
        if doc.page > 1:
            canvas.setFont("Helvetica", 7)
            canvas.setFillColor(GRAY)
            canvas.drawString(19 * mm, 10 * mm, "FARM DIGITAL TWIN  /  PROJECT GUIDE  /  2026-12-01")
            canvas.drawRightString(A4[0] - 19 * mm, 10 * mm, f"{doc.page}")
        canvas.restoreState()

    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph) and getattr(flowable, "_guide_level", None) is not None:
            level = flowable._guide_level
            text = flowable.getPlainText()
            key = f"g{self.seq.nextf('heading')}"
            self.canv.bookmarkPage(key)
            self.notify("TOCEntry", (level, text, self.page, key))


class Seq:
    def __init__(self):
        self.n = 0

    def nextf(self, _):
        self.n += 1
        return self.n


STYLES = getSampleStyleSheet()
STYLES.add(ParagraphStyle(name="TitleBig", parent=STYLES["Title"], fontName="Helvetica-Bold", fontSize=30, leading=36, textColor=INK, alignment=TA_LEFT, spaceAfter=16))
STYLES.add(ParagraphStyle(name="Subtitle", parent=STYLES["Normal"], fontName="Helvetica", fontSize=13, leading=18, textColor=GREEN, spaceAfter=12))
STYLES.add(ParagraphStyle(name="H1x", parent=STYLES["Heading1"], fontName="Helvetica-Bold", fontSize=20, leading=25, textColor=INK, spaceBefore=8, spaceAfter=11, keepWithNext=True))
STYLES.add(ParagraphStyle(name="H2x", parent=STYLES["Heading2"], fontName="Helvetica-Bold", fontSize=12, leading=15, textColor=GREEN, spaceBefore=8, spaceAfter=5, keepWithNext=True))
STYLES.add(ParagraphStyle(name="Bodyx", parent=STYLES["BodyText"], fontName="Helvetica", fontSize=9.1, leading=13, textColor=colors.HexColor("#283a34"), spaceAfter=6, alignment=TA_LEFT))
STYLES.add(ParagraphStyle(name="Small", parent=STYLES["BodyText"], fontSize=7.3, leading=9.5, textColor=GRAY, spaceAfter=3))
STYLES.add(ParagraphStyle(name="CodeLine", parent=STYLES["Code"], fontName="Courier", fontSize=7.1, leading=9, textColor=INK, backColor=PALE, borderPadding=4, spaceAfter=4))
STYLES.add(ParagraphStyle(name="Callout", parent=STYLES["BodyText"], fontName="Helvetica-Bold", fontSize=9, leading=13, textColor=INK, backColor=SAND, borderColor=GOLD, borderWidth=.7, borderPadding=7, spaceBefore=5, spaceAfter=8))
STYLES.add(ParagraphStyle(name="CoverKicker", parent=STYLES["Normal"], fontName="Helvetica-Bold", fontSize=10, leading=14, textColor=GOLD, spaceAfter=14))
STYLES.add(ParagraphStyle(name="TOCHeading", parent=STYLES["H1x"], fontSize=24))
STYLES.add(ParagraphStyle(name="Bulletx", parent=STYLES["BodyText"], leftIndent=12, firstLineIndent=-8, bulletIndent=2, spaceAfter=4))


def heading(title: str, level=0):
    style = "H1x" if level == 0 else "H2x"
    para = P(title, style)
    para._guide_level = level
    return para


def bullets(items: list[str]):
    return [Paragraph("- " + escape(clean(x)), STYLES["Bulletx"]) for x in items]


CHAPTERS: list[tuple[str, list[str], list[str] | None]] = [
    ("01. How to use this guide", [
        "This book is a map from the farm problem to the code. Start with the executive view, then choose a reading path: product users can read chapters 2-6 and 25-28; agronomists can focus on 10-21; developers can start at 7-9, 22-26, then the source catalog; reviewers can read evidence, limits, privacy, and HALO chapters.",
        "Three labels are used throughout. IMPLEMENTED means code exists. TESTED means a named command passed in the stated environment. VALIDATED means external accepted reference or field evidence supports the claim. These labels are deliberately not interchangeable. A passing unit test proves a code property, not crop yield accuracy.",
        "The repository changes over time. This guide is dated 2026-12-01. Current measured checks reported here are drawn from committed project logs and this guide-building session. If a statement is a design target rather than measured behavior, it is explicitly called a target or specification. Unavailable data are named as unavailable, never filled with invented values."
    ], ["Implementation, testing, integration, validation", "How to read the generated source catalog", "Status language and evidence rules"]),
    ("02. The project in one page", [
        "Farm Twin is a probabilistic, agent-assisted digital twin for small farms. It combines a spatial property record, weather and observation data, mechanistic crop/soil/energy models, uncertainty and decision analysis, and a human-approved workflow. The pilot context is Jodhpur, Rajasthan, where farm records are small and sparse-data behavior matters.",
        "The intended result is not a chatbot that guesses agronomy. It is a traceable chain: user inputs and provider data enter typed services; scientific kernels calculate state and scenarios; decision services compare options; explanations disclose assumptions; a person approves real-world action; observations and outcomes feed later evaluation.",
        "The browser demo is a narrower product slice. It reads demo farms and plots from PostGIS, supports irrigation-zone planning, setup and categorized uploads, and displays provider and model warnings. It explicitly labels its currently wired crop engine as native and not reference-matched. The demo does not establish field validation or make yield recommendations."
    ], ["The system's intended question", "What the current demo can and cannot do", "Why uncertainty and provenance are product features"]),
    ("03. Farm users and the practical workflow", [
        "A farmer begins by selecting a property and plot, then records only known details. The setup form asks for a farm reference point and accepts a caller-supplied WGS84 Polygon. The server validates the geometry and calculates area. Browser-only draft recovery can restore unfinished farm and plot form fields; credentials are not saved in that draft.",
        "A planner may draw irrigation zones over the illustrative plot canvas, choose an irrigation style, inspect area, and request a geometry evaluation. This is layout planning, not an irrigation prescription. The science and API service own calculations; the UI sends user actions and displays results.",
        "A data upload records the user's category, farm, optional plot, source, observation dates, file hash and bytes. It is IMPORTED and awaits parsing/review. Until a parser and human review workflow are implemented, the uploaded file is evidence held for later processing, not a verified soil test or measured observation.",
        "Advisers and administrators have role-based access. Viewers can read but cannot write. Recommendations, where configured, require an approval step. The current stack includes local demo identities and a fake language model path; those are test/demo choices, not production identity or live AI guarantees."
    ], ["Farmer path", "Adviser and reviewer path", "What uploads mean", "Consent, access and approval"]),
    ("04. Pilot geography and scale", [
        "The pilot is centered at 26.2389 degrees north, 73.0243 degrees east, timezone Asia/Kolkata, with local projected CRS UTM EPSG:32643. The nominal plot sizes are 800, 600, and 1,300 square feet. Using the exact conversion 1 sq ft = 0.09290304 m2, these are 74.3224, 55.7418, and 120.7740 m2.",
        "Two plots are smaller than a nominal 10 m by 10 m Sentinel-2 pixel. A satellite pixel can mix crops, bare soil, paths, roofs and neighboring land. A pixel-level vegetation signal therefore cannot be called a direct measurement of a single small plot without an explicit spatial mixing model and uncertainty. HALO's PlotPure proposal addresses this research problem but is not implemented.",
        "The seeded polygons are explicitly illustrative ESTIMATED geometry. Their areas are nominal and do not make them cadastral or surveyed boundaries. A reference point is not a boundary. Screen pixels cannot become WGS84 coordinates unless a map extent and coordinate reference transform are known."
    ], ["Coordinate reference systems", "Sub-pixel observations", "Demo polygon provenance"]),
    ("05. A-to-Z system architecture", [
        "The conceptual system separates presentation, API/application services, agent orchestration, deterministic tools, domain and science kernels, decision/calibration services, and persistence/provider boundaries. This separation lets the UI and LLM change without silently changing equations.",
        "At runtime, the React client calls a versioned FastAPI API. Authentication and authorization sit at the boundary. SQLApplicationService opens transaction-scoped Postgres sessions; repositories translate domain objects to ORM rows. Longer simulation and optimization work is submitted to a Postgres job queue and handled by a worker. The local demo wires selected adapters and fake LLM behavior.",
        "The blueprint is broader than the running demo. Not every planned provider, model, parser, scientific operation or agent is configured. Use the implementation status and result reports when distinguishing target architecture from current capability."
    ], ["Request path", "Science path", "Async job path", "Boundary and trust zones"]),
    ("06. Architecture diagram and design rules", [
        "The central design rule is agents orchestrate and kernels compute. An agent may select a tool, ask for missing input, summarize returned evidence, or wait for approval. It must not invent evapotranspiration, yield, a price or a measurement. Tool outputs carry units, provenance and evidence references.",
        "FarmState is the common domain contract for process models. Modules should exchange state and typed results rather than duplicate calculations in UI code. Model Protocols make it possible to choose a native approximation, a data-enhanced method, or an external reference adapter while declaring fidelity.",
        "Coupled processes have ordering and lag. The architecture uses an explicit one-day coupling boundary where feedback could otherwise create an algebraic loop. Deterministic seeds and explicit NumPy Generator instances support repeatable stochastic workflows."
    ], ["Component responsibilities", "Fidelity selection", "Deterministic coupling", "Failure and fallback boundaries"]),
    ("07. Runtime and important entry points", [
        "The current UI starts in frontend/ and is a Vite/React application. Its API client is configured with VITE_API_BASE_URL. It consumes generated operation identifiers from frontend/src/api/generated.ts. The UI should not contain scientific equations or silently substitute fixture responses.",
        "The API factory lives in farm_twin/api/routers.py and the local runtime assembly in farm_twin/api/runtime.py. SQL application logic is in farm_twin/api/service.py, demo adapters in farm_twin/api/demo_adapters.py, authentication/service wiring in the runtime factory, and jobs in farm_twin/api/jobs.py plus worker entry point farm_twin/api/worker.py.",
        "Database schema evolves through Alembic under migrations/. Docker Compose starts PostGIS and runtime services. scripts/run_all.ps1 checks Docker, waits for database health, applies migrations, seeds demo data, starts API/worker/frontend, polls readiness and opens the frontend. scripts/stop_all.ps1 stops tracked processes while keeping the database unless asked to stop it.",
        "The repository has legacy and current documentation paths. README.md and some implementation_status sections contain older status snapshots. For this guide's current demo evidence, prefer docs/RUN_NOW.md, docs/UPDATE_LOG.md RESUME_HERE, docs/PENDING.md, RESULT_W2A.md and the most recent FINAL_REPORT.md checkpoint."
    ], ["API process", "UI process", "Database and worker", "Source-of-truth documentation order"]),
    ("08. Domain class model", [
        "Property is the geographic and administrative parent. Plot belongs to a property and carries geometry, area, eligible/current land use and local CRS context. A FarmState composes soil layers, water, crop, solar, infrastructure and financial state for one simulation time.",
        "Observation describes a value tied to a time, variable, location and provenance. Estimate adds method, uncertainty and parent evidence. Prediction belongs to a model run and parameter set. These are different evidence classes and must not share a column that erases their origin.",
        "Scenario groups candidate assumptions and actions. A simulation run returns predicted trajectories. A payoff table converts scenario outcomes to decision-relevant values only when prices and costs are supplied. Recommendation is a proposal. Approval records an authorized human decision. Intervention records what was actually done. Outcome records what was observed later.",
        "ParameterSet and ModelRegistry events identify model versions, priors, data/code hashes and promotion decisions. The system should be able to explain which model and evidence generated a prediction."
    ], ["Core entity relationships", "Observation vs estimate vs prediction", "Scenario to outcome lifecycle", "Reproducibility metadata"]),
    ("09. Persistence and database architecture", [
        "PostgreSQL with PostGIS stores property geometry, plot geometry, observations, scenarios, jobs, recommendations, uploads and governance records. Alembic migrations are the schema-change history; SQLAlchemy ORM models describe application mappings; repositories own transaction-scoped persistence operations.",
        "The seed script is idempotent against the real PostGIS database. Demo accounts have generated local passwords in the ignored .env.local-credentials file. The password file is not committed or copied into documentation. The seed has one Jodhpur demo property, three illustrative plots and four role users.",
        "Migration 0004_document_ingestion adds durable categorized document upload records. The batch is atomic, content is hashed, duplicate uploads are identified by owner/property/plot/category/hash, and the API keeps file bytes separate from derived observations. Parser and review statuses remain pending.",
        "Other database-backed repositories include model governance, feature records, consent, offline queue, tombstones, agent checkpoint data, audit and jobs. Check docs/ERD.md for the current ERD and its explicit caveat: durable checkpoint storage exists but is not yet the native LangGraph checkpointer. Some legacy domain adapters are in-memory and not production persistence."
    ], ["Tables and keys", "Append-only vs mutable rows", "Migrations and forward compatibility", "What persistence is still partial"]),
    ("10. Provenance, missingness, and audit", [
        "MEASURED means directly observed in the field or by an instrument. IMPORTED means supplied by an external source or user-uploaded record. ESTIMATED means derived by a declared method and should carry uncertainty. MODEL_PREDICTED is generated by a model version and run. MISSING is a gap, not a numeric zero.",
        "A crop-file sentinel -9.0 means derive at run time, which should be represented as None until the correct derivation occurs. NASA POWER -999 means missing. These conventions prevent placeholder sentinels from propagating into equations as real measurements.",
        "Observations are append-only. A correction should supersede an earlier assertion, not erase provenance. Estimates need method, uncertainty and parents. Predicted results stay in a separate store. Actual cashflow and simulated cashflow are never summed as if they were both realized.",
        "Audit rows record actor, action, entity and before/after information. Append-only database triggers prevent mutation for protected logs. Privacy deletion is a controlled workflow: delete exportable user payloads, write a tombstone, and retain only data the policy requires. A code path or trigger is not a completed privacy policy."
    ], ["Five provenance categories", "Sentinel handling", "Correction and append-only rules", "Audit and privacy boundary"]),
    ("11. Geometry, GIS, and small plots", [
        "GeoJSON at the API boundary uses longitude/latitude in EPSG:4326. The service validates polygon validity, overlap and sibling constraints, chooses a local projected EPSG for area, then computes area in square meters. Internal science uses metric units; display conversions happen at the UI boundary.",
        "The canvas's seeded boundary coordinates are illustrative local feet for drawing zones. Browser coordinate conversion maps pointer coordinates to the plot canvas coordinate system, then store/service validation constrains zone geometry. The new map view box supports zoom/reset and touch pan. Pointer capture starts after a pan gesture exceeds four CSS pixels so a tap still selects a zone.",
        "The live API now supports PUT /api/v1/plots/{plot_id}. It validates caller-supplied polygon geometry against siblings, recalculates area, updates fields and writes an audit event. Real PostGIS tests and desktop/mobile Playwright tests cover editing, including a test that restores the seeded demo plot name.",
        "A freehand geographic boundary tool is not present. Without an imagery basemap, known extent, projection and scale, translating touchscreen pixels into WGS84 would fabricate coordinates. The current form accepts caller-supplied GeoJSON and makes no boundary survey claim."
    ], ["Geographic vs display coordinates", "Polygon validation", "Zone drawing/editing", "Why no screen-to-WGS84 shortcut"]),
    ("12. Remote sensing and mixed pixels", [
        "Sentinel-2 surface reflectance is a pixel observation, not a plot observation. For a 10 m band, a nominal pixel covers 100 m2. A 55.7 m2 or 74.3 m2 plot occupies less than one pixel and may influence surrounding mixed pixels through the point-spread function, georegistration error and neighborhood context.",
        "A scientifically defensible small-plot estimate needs geometry, pixel overlap weights, spatial response, a temporal crop prior and validation against ground measurements. The output should report uncertainty and must not be labeled measured canopy cover unless it truly is direct measurement.",
        "The ordinary GIS foundation contains Sentinel helpers and geometry operations; HALO PlotPure's unmixing network and related synthetic-mixture machinery remain stubbed. No field validated sub-pixel cover values are currently claimed."
    ], ["Pixel-to-plot aggregation", "Point-spread function intuition", "Validation design", "Current implementation boundary"]),
    ("13. Weather and reference evapotranspiration", [
        "Weather forcing includes maximum/minimum temperature, precipitation, solar radiation and humidity/wind when available. The FAO-56 Penman-Monteith method estimates reference evapotranspiration, ET0, as a combination of net-radiation and aerodynamic transport terms. Inputs have units and time alignment requirements.",
        "ET0 is atmospheric demand over a reference surface; it is not crop water use. Crop evapotranspiration is often expressed as ETc = Kc x ET0, with additional stress and wetting adjustments. If wind, humidity or radiation are unavailable, a fallback such as Hargreaves may be used only with an explicit ESTIMATED/low-confidence label.",
        "The golden Uccle reference check expects about 3.9 mm/day within 0.05 mm/day. Provider adapters include Open-Meteo, NASA POWER and SoilGrids boundaries; Agmarknet and IMD are not configured in the demo. Live service status is shown rather than silently filling absent data."
    ], ["ET0 physical terms", "ET0 is not crop ET", "Missing weather and fallbacks", "Provider freshness and provenance"]),
    ("14. Soil hydraulics and the water balance", [
        "A layered bucket model tracks water entering and leaving a soil profile. In conceptual form, change in storage equals precipitation plus irrigation plus capillary input minus runoff, evaporation, transpiration and drainage. Each term must use compatible depth units and a declared time interval.",
        "Available water depends on field capacity and wilting point: approximate plant-available water in a layer is (theta_FC - theta_WP) x layer depth. Pedotransfer functions estimate hydraulic properties from texture and organic matter when measurements are absent. Their output is ESTIMATED with parameter uncertainty, not a soil-lab result.",
        "The Curve Number runoff relation uses S = 25400/CN - 254 mm and initial abstraction Ia = 0.2S. Runoff is zero when P <= Ia; otherwise Q = (P-Ia)^2/(P+0.8S). A layered drainage model may use a conductivity/tau approximation. Preferential flow and lateral flow are not fully represented.",
        "Mass-balance is a correctness invariant: seasonal water closure must be within 0.5 mm, otherwise raise MassBalanceError. The balance test does not prove that each flux equation is an adequate representation of a real farm."
    ], ["Storage equation", "Pedotransfer functions", "Runoff and drainage", "Balance vs realism"]),
    ("15. Crop growth and the AquaCrop relationship", [
        "The AquaCrop family emphasizes canopy cover and water productivity. A simplified conceptual chain is temperature-driven development -> canopy expansion -> transpiration -> biomass accumulation -> harvest index -> yield. Water and temperature stresses alter expansion, stomatal conductance, senescence, pollination or harvest-index formation.",
        "Canopy cover is a state variable that links plant development to light interception and water use. Biomass can be represented as cumulative normalized transpiration multiplied by crop water productivity. Harvest index maps biomass to harvestable yield after crop-specific timing and stress adjustments. The exact reference model has detailed stage-dependent equations and management rules.",
        "The native Python engine remains experimental and diverges from the Tunis wheat reference. The reference adapter uses AquaCrop-OSPy 3.1.2, exposes daily ET0/CC/biomass/HI/irrigation, and matches the recorded six-season yield/SMT70/daily-CC checks. Demo stack deliberately still uses native engine and displays 'native engine not reference-matched'.",
        "The golden provides daily ET0 and CC but not daily Ks, biomass or HI targets. Do not claim those series match. The native-engine strict xfails remain. Reference-adapter success is simulator reproducibility, not field validation."
    ], ["Phenology and thermal time", "Canopy, transpiration and biomass", "Stress coefficients and harvest index", "Native vs reference adapter"]),
    ("16. Soil salinity, sodicity, nutrients, and carbon", [
        "Salinity is a concentration problem coupled to water storage and salt mass. Root-zone electrical conductivity ECe influences yield response. A simple Maas-Hoffman relation above a threshold uses relative yield = 100 - slope x (ECe - threshold), clipped to a physically meaningful range. Irrigation water and drainage move salt; leaching without drainage can redistribute rather than remove salt.",
        "Sodium adsorption ratio, SAR = Na / sqrt((Ca+Mg)/2), informs sodicity risk. An empirical SAR-to-ESP relation and conductivity adjustment are approximations, not full ion-exchange chemistry. Gypsum demand depends on exchangeable sodium, treated depth, bulk density, purity and incorporation assumptions.",
        "Nitrogen demand may be approximated by a dilution curve such as Nc = a x W^-b; P and K response can use empirical indices. These kernels require clear input provenance, crop stage and calibrated local parameters. A numerical result built from literature defaults is not a measurement.",
        "RothC tracks decomposable plant material, resistant plant material, microbial biomass, humified organic matter and inert organic matter. Pool transfer and CO2 loss depend on temperature, moisture, cover and clay. Carbon conservation relative error target is 1e-9. Local pool splits and moisture response remain uncertain."
    ], ["Salt mass and crop response", "Sodicity and amendment", "Nutrient demand", "RothC pools and conservation"]),
    ("17. Solar energy, shading, and agrivoltaics", [
        "Solar position depends on time, latitude, longitude, timezone and date. True solar noon at Jodhpur is about 12:36-12:45 IST because local longitude is west of the IST standard meridian. D6 uses a one-minute scan; an hourly minimum is a different sampling statistic and should not be mixed with true-noon values.",
        "The PV chain estimates irradiance on a tilted plane, module DC output and inverter AC output. Clear-sky reference values exercise the computation but do not represent observed farm generation. Row spacing and shadow length depend on sun elevation and geometry.",
        "Agrivoltaic radiation can alter beam, diffuse and ground-reflected light. Crop response to shade must be locally validated. The current model is experimental; a mathematically plausible shade-response exponent is not evidence of crop benefit.",
        "A unit and timestamp audit is essential: hourly W/m2 and daily MJ/m2/day are not interchangeable without integration and unit conversion. PV golden values and tolerances are listed in docs/spec_digest.md and model decisions."
    ], ["Solar-time geometry", "Irradiance to electrical energy", "Shadow and row geometry", "Agrivoltaic evidence status"]),
    ("18. Irrigation hydraulics", [
        "An emitter relation q = k h^x describes flow versus pressure head. Turbulent emitters often have x near 0.5; pressure-compensating emitters are nearer 0. Hazen-Williams approximates pipe friction for water under a defined unit convention. Its numerical constant is unit-specific; mixing meters, millimeters and m3/s invalidates the result.",
        "Emission uniformity summarizes distribution variation using manufacturing coefficient, emitter count and minimum/mean flow. Pump power follows hydraulic power rho g Q H divided by efficiency. Energy is power multiplied by duration. A layout solver must account for network topology and pressure variation.",
        "Partial wetting affects the effective soil evaporation/transpiration footprint and should not be approximated by watering the entire plot uniformly. Current hydraulics module has component and local layout foundations; multi-manifold tree solving and full spatial uniformity remain next steps."
    ], ["Emitter curves", "Pipe losses and EU", "Pump power and energy", "Partial wetting"]),
    ("19. Uncertainty and reproducible simulation", [
        "Aleatory uncertainty describes variation that remains even with better knowledge, such as weather sequence variability. Epistemic uncertainty describes lack of knowledge about parameters, soil properties, model discrepancy or prices. Keep these sources separate so a wide interval can be interpreted and targeted for data collection.",
        "Scenario generation draws weather and parameter combinations with an explicit RNG. Latin hypercube or Sobol designs can cover a parameter space efficiently. Every run should record seed, data hash, source commit, simulator version/hash and prior hash. A model artifact without these fields is difficult to reproduce.",
        "Historical replay and block bootstrap should preserve season structure. Randomly splitting daily rows leaks weather and seasonal state across training and test sets. Conformal intervals should be calibrated on held-out seasons, not random observations from the same season.",
        "An interval's stated coverage must be measured on a sufficiently independent sample. One held-out season gives limited evidence. Coverage is not a guarantee for a new climate regime or a spatially novel soil."
    ], ["Aleatory vs epistemic", "Sampling design and seeds", "Season-blocked evaluation", "Interpreting coverage"]),
    ("20. Calibration, hierarchy, and emulators", [
        "Calibration estimates uncertain parameters from observations. A multiplier model can adjust a physical-model prediction using a fitted factor. Hierarchical pooling shares information across farms or plots while shrinking sparse local estimates toward a regional distribution. Partial pooling is useful when local data are limited but should never disguise absent evidence.",
        "The project decision D1 requires several hundred pooled plot-seasons and improvement over the best simpler baseline on season-blocked holdout. The ladder is generic -> multiplier -> calibrated physical -> hybrid residual model; skill score SS = 1 - RMSE_candidate/RMSE_baseline and must be positive. Stability and drift gates are separate from one-time skill.",
        "FastTwin is an experimental emulator trained on simulator outcomes to make fast predictions. The recorded real AquaCrop benchmark used 50 LHS parameter sets across six Tunis seasons, 300 simulator outcomes, one held-out season and seed 181. It measured 0.92 split-conformal coverage, RMSE 0.23296 t/ha and prediction-only speed ratio 147842x for that artifact. A separate D1 comparison found SS 0.78088 against a same-holdout calibrated multiplier; it was not promoted because there was only one held-out year and no prior promoted model version.",
        "Simulator-generated truth is not field truth. Do not promote a model only because it emulates the simulator accurately. Out-of-range input guards should fail safely or fall back to an established model rather than extrapolate silently."
    ], ["Parameter inference", "Hierarchical shrinkage", "Promotion gate", "Emulator evidence and limits"]),
    ("21. Optimization, CVaR, finance, and VOI", [
        "A decision engine compares actions over scenarios. First build a payoff table from physically simulated outcomes and supplied prices, costs, constraints and time horizon. Without prices or tariffs, finance outputs are missing; R12 prohibits invented tariffs, subsidies or market prices.",
        "Conditional Value at Risk at confidence alpha summarizes the mean of the adverse tail of loss. The Rockafellar-Uryasev form minimizes eta + (1/(1-alpha)) E[(loss-eta)+]. A linear/MILP formulation introduces auxiliary variables for each scenario. Lambda controls the tradeoff between expected value and tail risk. At lambda = 0, the prototype should match the expected-value optimum.",
        "Pareto filtering preserves nondominated options across objectives such as return, water, carbon and risk. Stability analysis asks whether small changes in scenario weights or inputs change the decision. An optimizer is only as trustworthy as its payoff table, constraints and data.",
        "EVPI is expected value of perfect information; EVSI is expected value of sample information and must be <= EVPI. VOI ranks measurements by how much they could improve decisions, net of measurement costs. Synthetic benchmark values are algorithm tests, not farm economic estimates."
    ], ["Payoff table", "CVaR mathematics", "Pareto and robustness", "EVPI / EVSI and measurement design"]),
    ("22. Agents, tools, approvals, and safety", [
        "The intended agent design has a supervisor and specialized workers for intake, ingestion, quality, geospatial, soil, agronomy, water, solar, finance, risk, planning, calibration, explanation and governance. Agents organize tasks; deterministic typed tools return calculations.",
        "Tool governance should enforce allowlists, schema validation, role and resource checks, argument bounds, timeouts, evidence, and audit. A refusal is required when the request is unsafe or evidence is absent. Injection content from uploaded documents is untrusted data, not system instruction.",
        "Human approval interrupts precede actions with real-world impact. Tokens should be unguessable, scoped, expiring, single-use and bound to the exact proposed action. The runtime demo supports fake LLM SSE and approval flow. Production graph-native durable checkpoint integration remains partial.",
        "Groundedness should compare claims with tool evidence; it should not reward fluent unsupported narrative. Tool ordering, incorrect arguments, token expiry/reuse, refusal and injection tests belong in the eval suite."
    ], ["Supervisor-worker pattern", "Tool contract and evidence", "Approval lifecycle", "Safety evaluation"]),
    ("23. HALO from first principles", [
        "HALO means Hierarchical Amortized Local Optimization. It is a proposed simulation-based inference and sequential experimental-design system. Conventional calibration solves a new posterior inference problem for each farm/observation set. Amortized inference trains a conditional model across many simulated farms so runtime inference can be fast for a new sparse observation set.",
        "Bayes' rule gives p(theta | y, c) proportional to p(y | theta, c) p(theta | c), where theta is a parameter vector, y observations and c context such as soil/weather. Simulation-based inference is useful when the likelihood is implicit: the simulator generates data for theta, but an analytic likelihood is unavailable or impractical.",
        "HALO's set encoder is intended to accept irregular, multimodal, asynchronous observations without depending on their ordering. Induced Set Attention Blocks use learned inducing points to reduce quadratic attention cost; Pooling by Multihead Attention summarizes a set; FiLM conditions representations on farm context; a flow head represents a flexible posterior distribution.",
        "A normalizing flow transforms a base density through invertible maps and uses the change-of-variables formula: log p(theta) = log p(z) + log|det dz/dtheta|. Spline flows increase flexibility while preserving invertibility. Flow matching instead learns a vector field that transports a simple base distribution toward the target over a finite integration path.",
        "The config/spec targets include four ISAB blocks, 16 inducing points, hidden dimension 128, four attention heads, four PMA seeds, 256-dimensional context embedding, eight spline coupling layers, and an inference target <=10 ms/zone on CPU. These are specification settings, not measured runtime behavior."
    ], ["Bayesian calibration", "Simulation-based inference", "Set attention architecture", "Normalizing flows", "Specification is not implementation"]),
    ("24. HALO hierarchy, diagnostics, and PlotPure", [
        "The hierarchical HALO design has global, regional and local parameter levels. Partial pooling lets a plot with few observations borrow information while retaining local uncertainty. A discrepancy model represents the possibility that simulator output differs systematically from the real process; it is not a free correction term that can be fit without evidence.",
        "Simulation-Based Calibration (SBC) checks whether posterior ranks are uniform when parameters are sampled from the prior and observations generated by the assumed model. TARP measures coverage calibration. C2ST asks whether a classifier can distinguish samples from the candidate posterior and a trusted reference. These diagnostics detect different failure modes and none alone proves field validity.",
        "Conformal prediction calibrates residual quantiles on held-out seasons. A TypicalityGate is meant to detect observations or contexts outside the training distribution. If typicality fails, the safe behavior is a transparent fallback to a calibrated non-HALO backend, not confident extrapolation.",
        "HALO-D ranks measurements by expected information gain or expected decision value, while accounting for identifiability and cost. PlotPure is a proposed sub-pixel operator: rasterize plot geometry, compute overlap and sensor PSF weights, mix pixel spectra, combine temporal priors, then estimate pure-plot vegetation cover with uncertainty.",
        "HALO algorithmic inference, training and PlotPure internals remain NotImplementedError stubs under the explicit owner boundary. Types, configuration and Protocol seams exist, but HALO is not an available inference service or implemented neural architecture, and is not evidence that any crop parameter has been calibrated. The checklist enumerates outstanding functions."
    ], ["Hierarchical pooling and discrepancy", "SBC / TARP / C2ST", "Conformal fallback", "HALO-D and PlotPure", "Owner boundary and current status"]),
    ("25. API and frontend contract", [
        "OpenAPI is generated by FastAPI route declarations. The TypeScript operation catalog is generated from OpenAPI; after plot editing, the current generator measured 50 operation contracts. Contract tests compare route shapes and responses. Runtime validation should reject malformed server payloads rather than letting UI assumptions silently drift.",
        "The service exposes properties, plots, zones, observations, job status, scenarios, optimization, recommendations, coach and agent paths, providers and document uploads. The exact enabled operations depend on runtime wiring. Not every scientific adapter is a live provider; 'NOT CONFIGURED' is a meaningful user state.",
        "The Farm setup interface reads and writes real PostGIS records. Plot editing sends its GeoJSON polygon to the API, which validates and recomputes area. The planner canvas draws irrigation zones and uses the existing backend/store operations. A `DEMO DATA` banner and native-engine warning must_show state communicate limits.",
        "Test results for the current UI include 42 Vitest unit checks, production TypeScript/Vite build, and a live desktop/mobile Playwright matrix. One desktop-only touch-cancel case is intentionally skipped; native iOS Safari was not run."
    ], ["API routing and operation IDs", "Type safety and runtime validation", "Frontend feature boundary", "Current browser evidence"]),
    ("26. Jobs, uploads, and operational durability", [
        "Long simulations and optimization are queued rather than run synchronously inside a request. A job lifecycle typically has queued, claimed/leased, running, succeeded or failed states with progress and result references. Idempotency keys protect retryable writes from duplicate side effects.",
        "The demo runbook starts PostGIS, applies Alembic migrations, seeds illustrative data, starts API/worker/frontend and polls `/health` and `/ready`. A user can stop API, worker and frontend while leaving PostGIS running. Logs are stored under logs/. The stack was restarted after code changes and is currently healthy.",
        "Uploads enforce a 25 MiB aggregate limit, signature/content sniffing for supported file types, role checks, property/plot association validation, hash-based duplicate detection and atomic batch persistence. A virus scanner hook and category parsing/review pipeline are not yet production-complete.",
        "The local demo config uses RATE_LIMIT_PER_MIN=400 to run the complete combined browser matrix. The API's service default and low-limit rate test remain 120/minute. This is a local test/demo setting, not a recommendation for public deployment."
    ], ["Job queue semantics", "Run/stop sequence", "Upload boundaries", "Rate-limit configuration caveat"]),
    ("27. Testing and evidence model", [
        "Tests are layered. Pure-kernel unit tests check equations and invariants. Golden tests compare accepted references. Real-PostGIS tests exercise migrations, repositories and API transactions. Contract tests check API schema. Browser tests exercise actual UI/API workflows. Accessibility scans are separate evidence. Performance benchmarks need a recorded machine, workload, code commit and seed.",
        "Never loosen a scientific tolerance to make a test pass. Diagnose the first divergent variable/day. If a test is ultimately xfailed after two real diagnosis attempts, mark it strict and log the reason. Do not delete xfails until the test truly passes against the reference.",
        "Current local guide-generation session measured: 42 frontend unit tests passed; Vite/TypeScript production build passed; full live Playwright 21 passed and one expected desktop-only skip; both configured axe scans passed; focused real PostGIS plot edit 1 passed; focused Ruff passed for the new API change.",
        "The latest previously recorded complete Python suite measured 201 passed, 17 skipped and 3 xfailed, with 61% whole-package statement coverage. That run predates the newest API plot-edit route; a complete Python suite was not rerun for this PDF. Do not present prior values as this-session test results."
    ], ["Test pyramid", "Scientific debugging discipline", "Current-session evidence", "Older recorded Python baseline"]),
    ("28. Scientific evidence and known limits", [
        "The D8 AquaCrop-OSPy 3.1.2 reference adapter recorded rainfed yields 8.9314, 8.3952, 9.1391, 8.7846, 8.7176, 8.9238 t/ha, each within 3% of the six Tunis golden targets. SMT70 irrigation recorded 38.25, 90.10, 61.60, 115.38, 50.00, 37.71 mm, within 5 mm. It compared 2,069 daily canopy rows with maximum absolute error 0.00001036.",
        "The native engine's strict Tunis tests remain xfailed because native/reference divergences remain. The fixture does not have daily Ks, biomass or HI target series, so those outputs are not claimed golden-matched. The demo uses the native engine and clearly says so.",
        "E1-E4 are NOT RUN/NOT MEASURED where pinned simulator versions, immutable experiment inputs, observations or verified economic data are unavailable. An unavailable result is not zero, failure or a guessed replacement.",
        "No field validation is claimed for crop yield, salinity, nutrient response, agrivoltaics, small-plot remote sensing, recommendations or economics. Validation requires independent measured data and appropriate season/field splits."
    ], ["Reference-adapter numbers", "Native-model divergence", "E1-E4 constraints", "What validation would require"]),
    ("29. Model fidelity and warnings", [
        "L1 is a fast native or simplified model. L2 uses richer site-specific measurements or process detail. L3 is an external detailed model used as cross-check. These levels trade computation, data needs and process detail; none is automatically more correct for a given farm.",
        "A report should state fidelity per process: weather source, ET0 method, soil hydraulic data source, water-balance form, crop engine/version, salinity/nutrient status, solar method, uncertainty and economic assumptions. Experimental or placeholder processes carry a must_show warning that UI/agents cannot hide.",
        "A golden simulator comparison is a reproducibility check. Independent field validation tests transport to reality. Calibration checks whether parameters fit a dataset. A promotion gate checks whether a candidate is safe to replace a baseline. These are distinct evidence questions."
    ], ["Fidelity levels", "Warnings and reports", "Reproducibility vs field validity"]),
    ("30. Security, privacy, licences, and operations", [
        "Authentication must use a trusted identity verifier, not a permissive development fallback. Role-based authorization is checked at API resources. CORS should use an explicit allowlist. Secrets stay in environment/config files excluded from version control. Logs should avoid raw credentials and unnecessarily sensitive observations.",
        "Append-only audit, upload limits and sniffing, rate limiting, backup/restore, SBOM, licence audit, data export/delete and consent are hardening requirements. Some tool scripts and append-only triggers exist, but a real public-deployment security review and durable shared limiter/audit/privacy design remain incomplete.",
        "License boundaries matter: GPL/AGPL/EUPL tools must not enter the permissively licensed in-process runtime path contrary to R7. External crop model integrations should run out-of-process or behind an API. Check docs/licence_register.csv before adding dependencies.",
        "The stack is for local demonstration. It binds on loopback in the run script. Do not expose it publicly until identity, secret management, rate limiting, auditing, retention, backups and operational monitoring are reviewed."
    ], ["Identity and role boundaries", "Privacy lifecycle", "Dependency licensing", "Local demo vs deployment"]),
    ("31. How to navigate the repository", [
        "At the root, pyproject.toml and requirements files define Python packaging/dependencies. tasks.yaml and status.yaml are machine-readable task/status ledgers. FINAL_REPORT.md summarizes measured acceptance status. RESULT_W*.md files record workstream evidence. docs/UPDATE_LOG.md is the chronological resume log and docs/PENDING.md is generated from the task ledger.",
        "farm_twin/ contains application code, grouped by domain or capability. tests/ contains kernel, API, DB, workflow, browser and golden tests. migrations/ captures schema evolution. frontend/ contains the browser planner. scripts/ contains local-stack, backup and automation helpers. experiments/ contains reproducible research entry points.",
        "The source catalog following this chapter is generated from the current Python package and frontend TypeScript files. Each entry includes path, module documentation when present, top-level public types/functions and selected local imports. It is a navigation aid; code and tests remain authoritative.",
        "A reading strategy: read a public contract, read its implementation, read its test, then check status/result docs. For a scientific value, trace units, provenance, equation, input availability time, uncertainty and test evidence. For API persistence, trace route -> service -> repository -> migration -> real DB test."
    ], ["Root files", "Package layout", "Source catalog method", "Trace one behavior end-to-end"]),
    ("32. Role-specific learning paths", [
        "Farmer or adviser: start with chapters 2-4, then 25-26, and read chapter 28 before interpreting any model output. Practice distinguishing a measured value, imported document, estimate and simulated result. The current demo is illustrative and its engine warning is meaningful.",
        "Agronomist: read chapters 10-21, then inspect the relevant module README and `RESULT_W2A.md`. Check crop stage, water stress, soil inputs, climate window and calibration evidence before interpreting a yield result. Ask whether the plot is below satellite pixel scale.",
        "Backend developer: read chapters 5-10 and 25-27. Trace runtime factory injection, RBAC, transaction, repository and migration. Use the real PostGIS container for DB tests; do not mock database behavior required by acceptance.",
        "ML/research developer: read chapters 19-24 and 28-29, plus `docs/model_decisions.md` and `docs/verification_log.md`. Preserve season-blocked validation, independent holdout evidence, data/code/prior/simulator hashes, and baseline comparison. HALO internals are reserved for the project developer.",
        "Operator/security reviewer: read chapters 26-30, docs/RUN_NOW.md, docs/PRIVACY.md, docs/SECURITY_CHECKLIST.md and runbooks. The locally running demo is not a public deployment."
    ], ["Farmer and adviser", "Agronomist", "Backend and data engineering", "Research and ML", "Operations and security"]),
    ("33. Glossary", [
        "AET: actual evapotranspiration; API: application programming interface; AquaCrop: FAO crop-water productivity model family; C2ST: classifier two-sample test; CC: canopy cover; CN: curve number; CRS: coordinate reference system.",
        "CVaR: conditional value at risk; DAP: days after planting; DCF: discounted cash flow; ECe: electrical conductivity of saturated-paste soil extract; ET0: reference evapotranspiration; ETc: crop evapotranspiration; EVPI/EVSI: expected value of perfect/sample information.",
        "FarmState: typed representation of a farm/plot state at a time; HALO: Hierarchical Amortized Local Optimization; HI: harvest index; IMPORTED/MEASURED/ESTIMATED/MODEL_PREDICTED/MISSING: provenance labels; LHS: Latin hypercube sampling; MILP: mixed-integer linear program.",
        "PostGIS: spatial extension for PostgreSQL; PTF: pedotransfer function; SBC: simulation-based calibration; SMT: soil-moisture threshold irrigation; Sobol index: variance-based sensitivity measure; VOI: value of information; WGS84: global geographic coordinate reference system commonly used by GeoJSON."
    ], ["Agronomy and spatial terms", "Inference and decisions", "Software and provenance"]),
    ("34. References and evidence trail", [
        "The repository's authoritative technical sources are the four specification PDFs under docs/specs/: FarmTwin V2 Prompt Series; Farm Digital Twin Master Technical Reference; Build Your Own Farm Brain; and HALO Technical Model Specification. `docs/spec_digest.md` is a compact secondary index for constants and worked values.",
        "Implementation evidence is recorded in RESULT_W*.md, RESULT_HALO_SKELETON.md, RESULT_INTEGRATION.md, FINAL_REPORT.md, docs/verification_log.md and docs/UPDATE_LOG.md. Read those for test commands, seeds, data hashes, simulator versions and open issues. Do not treat specification text as proof that code exists.",
        "Key architectural references: docs/blueprint/02_Architecture/System_Architecture.md, Data_Flow.md, Domain_And_Provenance.md; docs/ERD.md; docs/model_decisions.md; docs/dependency_inventory.md; docs/RUN_NOW.md; and the per-package README files. The file catalog names exact implementation paths for follow-up.",
        "External agricultural theory in this guide is explanatory and paraphrased from the repository's cited specification/source notes. Parameter values marked literature or unverified require the cited original source or a caveat in docs/verification_log.md before being used as validated local values."
    ], ["Specification PDFs", "Result and verification records", "Architecture and implementation maps", "Citation and uncertainty discipline"]),
]


def module_card(path: Path):
    rel = path.relative_to(ROOT).as_posix()
    raw = path.read_text(encoding="utf-8", errors="replace")
    doc = ""
    symbols: list[str] = []
    imports: list[str] = []
    try:
        if path.suffix in {".ts", ".tsx"}:
            exports = re.findall(r"(?m)^\s*export\s+(?:default\s+)?(?:async\s+)?(?:function|class|const|type|interface|enum)\s+([A-Za-z_$][\w$]*)", raw)
            imports = re.findall(r"from\s+['\"](\.{1,2}/[^'\"]+)['\"]", raw)
            doc = f"Frontend {path.suffix[1:]} module in `{path.parent.name}`. Its exported UI/API/state symbols are listed below."
            symbols = [f"export {name}" for name in exports]
        else:
            tree = ast.parse(raw)
            doc = ast.get_docstring(tree) or ""
            for node in tree.body:
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and not node.name.startswith("_"):
                    if isinstance(node, ast.ClassDef):
                        names = [n.name for n in node.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and not n.name.startswith("_")]
                        label = f"class {node.name}" + (f" ({', '.join(names[:5])})" if names else "")
                    else:
                        args = ast.unparse(node.args) if hasattr(ast, "unparse") else "..."
                        label = f"{node.name}({args})"
                    symbols.append(label)
                elif isinstance(node, ast.ImportFrom) and node.level:
                    prefix = "." * node.level + (node.module or "")
                    imports.append(prefix)
    except SyntaxError as exc:
        doc = f"Source could not be parsed by the guide's static AST inventory: {exc.msg}."
    if not doc:
        package = path.parent.name
        doc = f"No module docstring is present. This file belongs to the `{package}` package; infer its exact behavior from the named APIs below and their tests."
    words = re.sub(r"\s+", " ", clean(doc)).strip()
    if len(words) > 600:
        words = words[:597].rsplit(" ", 1)[0] + "..."
    result = [rich(f"<b>{escape(rel)}</b>", "H2x"), P(words)]
    if symbols:
        result.append(P("Public top-level API: " + "; ".join(symbols[:12]), "Small"))
    if imports:
        result.append(P("Selected local dependencies: " + ", ".join(dict.fromkeys(imports[:8])), "Small"))
    result.append(Spacer(1, 4 * mm))
    return result


def source_catalog():
    py = sorted((ROOT / "farm_twin").rglob("*.py"))
    ts = sorted((ROOT / "frontend" / "src").rglob("*.ts")) + sorted((ROOT / "frontend" / "src").rglob("*.tsx"))
    files = py + ts
    content = [heading("Appendix A. Source-by-source module catalog"),
               P(f"Static inventory generated on 2026-12-01 from {len(py)} Python package modules and {len(ts)} frontend TypeScript files. Each entry gives the module's declared purpose when documented and its public top-level API. This is not a substitute for reading source and tests."),
               P("Paired entries share a page where space permits. Paths are repository-relative. Internal `_private` symbols are omitted from the API list; the source itself remains authoritative."), PageBreak()]
    for i in range(0, len(files), 2):
        group = []
        for path in files[i:i+2]:
            group.extend(module_card(path))
        content.append(KeepTogether(group))
        content.append(PageBreak())
    return content


def appendix_tests():
    roots = ["tests", "experiments", "migrations", "scripts", "tools"]
    content = [heading("Appendix B. Tests, experiments, migrations, scripts"),
               P("These supporting trees are not included as 1-page cards because they contain fixtures, generated artifacts and numerous small tests. The entries below group them by job; open tests/TEST_INDEX.md for the generated function-level index."),
               ArchitectureDiagram("Evidence pipeline", [("Specification", "acceptance criteria"), ("Implementation", "source and migrations"), ("Test", "named executable check"), ("Measured output", "RESULT / verification log")]),
               P("Golden fixtures live in tests/golden/. They must remain unchanged unless the governing reference is explicitly revised. Tests in tests/ cover pure scientific kernels, mass-balance invariants, persistence, API contracts, workflow safety and browser behavior. The `tests/TEST_INDEX.md` index maps test names to source paths."),
               P("`experiments/` contains reproducible analysis entry points. E1-E4 blockers are written as NOT RUN/NOT MEASURED when required pinned data or economic inputs are missing. `migrations/versions/` holds additive schema revisions; tests/migrations and real PostGIS verify the live schema. `scripts/` starts, stops, seeds and maintains the stack. `tools/` generates status/OpenAPI/test indexes, checks mypy baseline and audits release artifacts."),
               P("Current tested run details belong to the dated update log. For this guide session: 42 frontend unit tests, production build, 21 live Playwright passes and 1 expected desktop-only skip, plus the focused PostGIS plot edit check. Prior full Python result: 201 passed, 17 skipped, 3 xfailed; not rerun for this PDF."), PageBreak()]
    for root in roots:
        paths = sorted((ROOT / root).rglob("*.py")) if (ROOT / root).exists() else []
        if root == "tests":
            paths += sorted((ROOT / root).rglob("*.spec.ts"))
        names = [p.relative_to(ROOT).as_posix() for p in paths]
        content.append(heading(f"{root}/ index", 1))
        content.append(P(f"Measured catalog count: {len(names)} files. Organized names below; use the repository for their full test/source details."))
        for j in range(0, len(names), 4):
            content.append(P("<br/>".join(escape(n) for n in names[j:j+4]), "Small"))
        content.append(PageBreak())
    return content


def build():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc = GuideDoc(str(OUT), pagesize=A4, title="Farm Twin A-to-Z Project Guide", author="Farm Twin Project", subject="Architecture, agricultural theory, technical theory, source catalog and implementation status")
    doc.seq = Seq()
    story = []
    story += [Spacer(1, 23 * mm), P("FARM DIGITAL TWIN  /  FIELDNOTE", "CoverKicker"), P("A-to-Z Project Guide", "TitleBig"), P("Agricultural theory, technical architecture, code navigation, tested behavior and what remains unfinished", "Subtitle"), Spacer(1, 8 * mm)]
    story.append(ArchitectureDiagram("From farm evidence to human-approved action", [("Farm and plot", "geometry + user facts"), ("Data and provenance", "MEASURED / IMPORTED / ESTIMATED"), ("Science kernels", "water / crop / soil / energy"), ("Scenarios and decisions", "uncertainty + payoff + constraints"), ("Human review", "approve / reject / learn")], height=90 * mm))
    story += [Spacer(1, 14 * mm), P("Prepared from the repository state and measured project records as of 2026-12-01. This is an explanatory guide, not a scientific validation certificate.", "Callout"), P("Includes current desktop/mobile demo architecture, domain and persistence diagrams, agricultural and statistical foundations, HALO design explanation, repository module catalog, test evidence and open limitations.", "Bodyx"), PageBreak()]
    story += [heading("Reader map"), P("A practical way through a large technical system"), P("The first 34 chapters explain the product, agricultural foundations, software architecture, evidence and operating model. Appendix A then indexes each current Python and frontend module. Appendix B groups tests, experiments, migrations, scripts and tools."), P("Use the table of contents to jump by perspective. The guide intentionally repeats a few core distinctions - especially provenance, simulator matching vs field validation, and specification vs implementation - because they matter at several layers."), PageBreak()]
    toc = TableOfContents()
    toc.levelStyles = [ParagraphStyle(fontName="Helvetica-Bold", fontSize=10, name="TOC0", leading=14, textColor=INK, leftIndent=0), ParagraphStyle(fontName="Helvetica", fontSize=8, name="TOC1", leading=10, textColor=GRAY, leftIndent=12)]
    story += [heading("Contents"), toc, PageBreak()]
    for title, paragraphs, subheads in CHAPTERS:
        story.append(heading(title))
        story.append(P(subheads[0] if subheads else "Project context"))
        if title.startswith("05."):
            story.append(ArchitectureDiagram("Runtime layers", [("React client", "planner and setup"), ("FastAPI API", "auth / contracts / rate guard"), ("Application services", "transactions / repositories"), ("Science + decision services", "models / jobs / agents"), ("PostGIS + providers", "records / data / files")]))
        elif title.startswith("08."):
            story.append(DomainClassDiagram())
        elif title.startswith("09."):
            story.append(ArchitectureDiagram("Persistence concepts (simplified; see docs/ERD.md)", [("property", "1 -> many plots"), ("plot", "observations / states"), ("document_upload", "raw bytes + IMPORTED metadata"), ("simulation_job", "status + output reference"), ("model registry", "append-only lifecycle events"), ("consent / tombstone", "purpose + deletion block"), ("agent checkpoint", "durable seam; not native graph wiring")], height=90 * mm))
        elif title.startswith("23."):
            story.append(ArchitectureDiagram("HALO inference concept (specification only)", [("Prior + context", "theta, weather, soil"), ("Simulator", "generate synthetic observations"), ("Set encoder", "unordered sparse evidence"), ("Flow posterior", "amortized p(theta | y,c)"), ("Diagnostics + gate", "SBC / TARP / C2ST / fallback")], height=84 * mm))
        for j, paragraph in enumerate(paragraphs):
            if j < len(subheads):
                story.append(heading(subheads[j], 1))
            story.append(P(paragraph))
        if title.startswith("07."):
            story.append(ArchitectureDiagram("Synchronous request path", [("Browser", "HTTPS / JSON"), ("API route", "auth + validate"), ("SQL service", "transactional write"), ("Repository", "session scope"), ("PostGIS", "durable state")], height=105 * mm))
        if title.startswith("08."):
            story.append(P("Simplified UML-style view: entities are concepts; exact field names and relationships are in the Python domain types and database models. Geometry and state payload details are intentionally omitted from this overview." , "Small"))
        if title.startswith("24."):
            story.append(P("HALO checklist modules include prior.py, context.py, obs_process.py, tokenizer.py, encoder.py, flows.py, hierarchy.py, discrepancy.py, diagnostics.py, design.py, plotpure/*, infer.py, registry.py and simulator wrappers. The checklist marks the algorithmic functions as unimplemented. Do not build an inference result by importing these stubs." , "Callout"))
        story.append(PageBreak())
    story.extend(source_catalog())
    story.extend(appendix_tests())
    story.extend([heading("Appendix C. Units and invariant quick reference"), P("Internal units: mm and mm/day for water; m and m2 for geometry; m3/m3 for volumetric water content; degC; MJ/m2/day for daily energy or W/m2 for hourly irradiance; t/ha or kg/ha for crop and nutrient mass; INR and kWh for finance/energy; dS/m for salinity."), P("Water seasonal mass balance: tolerance 0.5 mm. Salt balance: 1 kg/ha. Nitrogen balance: 0.5 kg/ha. Carbon balance: relative 1e-9. Zone area conservation target: 0.05 sq ft. Solar-position golden tolerance: 0.1 degrees. Crop goldens: rainfed yield +/-3%, seasonal SMT70 irrigation +/-5 mm, daily CC +/-0.01."), P("When a value is not present, keep null/MISSING; never convert missing to zero. Do not use hard-coded market assumptions. A model output stays distinct from an observation."), PageBreak(), heading("Appendix D. Final interpretation"), P("The repository contains a substantial set of scientific kernels, domain types, API paths, persistence, UI and governance scaffolding. Selected slices have real tests and live PostGIS/browser evidence. The system as a whole remains a work in progress: many modules are only specified or partial, some model behavior is experimental, and field validation is not established."), P("The safest way to understand any output is to trace: source -> units -> provenance -> transformation -> model/version -> uncertainty -> test evidence -> decision role. If one link is absent, keep the corresponding uncertainty or status visible."), P("This guide should be updated when the architecture, migrations, model evidence, HALO ownership boundary, or runtime changes. Its source catalog is reproducible by rerunning tools/build_project_guide.py."), P("End of guide", "Callout"), PageBreak(), heading("Appendix E. Source and specification map"), P("Specification PDFs in docs/specs are the primary design references: FarmTwin_V2_Prompt_Series.pdf defines V2-00 through V2-16; FarmDigitalTwin_Master_Technical_Reference.pdf covers end-to-end science and systems; Build_Your_Own_Farm_Brain.pdf covers the staged implementation and experiments; HALO_Technical_Model_Specification.pdf is the detailed HALO design. They describe intended requirements and theory; they are not proof that code was implemented."), P("Start with docs/spec_digest.md for equations, constants and tolerances. Then read the relevant prompt in docs/blueprint/09_Codex_Prompts/ and the model fidelity matrix. Use docs/model_decisions.md for resolved conflicts and docs/verification_log.md for constants that remain unverified."), P("For current implementation status, read tasks.yaml, status.yaml, docs/STATUS.md and docs/PENDING.md. For live behavior and demo limitations, read docs/RUN_NOW.md and docs/UPDATE_LOG.md. For measured engineering evidence, read the matching RESULT_W*.md and FINAL_REPORT.md. The test inventory is tests/TEST_INDEX.md."), P("Source citations should remain attached to specific constants and claims when this guide is expanded. Do not elevate a literature default into a locally validated value without verification."), PageBreak(), heading("Appendix F. File catalog interpretation"), P("The module catalog is generated from the current filesystem. Python files are parsed with Python's AST without importing or executing them. TypeScript/TSX exports and local imports are collected textually. Module docstrings are clipped for legibility; the catalog may miss dynamically created APIs and is not a complete call graph."), P("The catalog covers 188 farm_twin Python files and 14 frontend TypeScript/TSX files as counted during generation. It does not list every CSS asset, fixture, JSON data file, golden, dependency lock, or generated screenshot. Use `rg --files` for a complete current filesystem inventory."), P("This guide is a learning aid. Before changing behavior, confirm current source, tests, migration history and status. Do not use a prose description to override an executable contract or explicit project rule.")])
    doc.multiBuild(story)
    print(f"Wrote {OUT}")


if __name__ == "__main__":
    build()
