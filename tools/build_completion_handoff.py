"""Build a two-page handoff of remaining research and system responsibilities."""
from pathlib import Path

from reportlab.pdfgen import canvas

from build_farm_twin_books import W, H, INK, MUTED, GREEN, base, para, section, diagram

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "output" / "pdf" / "Farm_Twin_Completion_Handoff.pdf"


def heading(c, number, title, subtitle):
    base(c, "COMPLETION HANDOFF", number)
    y = para(c, f"SECTION {number}  /  OWNER ACTIONS", 46, H-60, W-92, 10, 14, GREEN, True) - 8
    y = para(c, title, 46, y, W-92, 24, 29, INK, True) - 10
    return para(c, subtitle, 46, y, W-92, 11, 16, MUTED) - 20


def finish(c, y, note):
    y = para(c, note, 46, y, W-92, 9, 13, MUTED)
    if y < 46:
        raise ValueError(f"Page overflow at {y}")
    c.showPage()


def main():
    OUT.parent.mkdir(parents=True, exist_ok=True)
    c = canvas.Canvas(str(OUT), pagesize=(W, H))
    c.setTitle("Farm Twin Completion Handoff")
    y = heading(c, 1, "Research paper", "Independent evidence and study decisions require the research team.")
    y = section(c, "1  /  Freeze the protocol", "Choose the primary endpoint, strongest feasible comparator, practical improvement threshold, guardrails and season or field holdouts. Register these before opening the test data. Obtain consent and data-use rights.", y)
    y = section(c, "2  /  Obtain independent records", "FT01 needs dated flowering observations, issue-time forecasts and response timing. FT02 needs metered flow, power interruptions, storage and soil trajectories. FT03 needs audited advances, grades, deliveries and payment dates. FT04 needs an independent failure task and matched training and evaluation budgets.", y)
    y = section(c, "3  /  Evaluate each claim", "Compare FT01 warning loss and burden, FT02 deficit at equal water entitlement and delivered volume, FT03 shortages and cash reconciliation at equal capital, and FT04 distinct failures per total cost. Use blocked splits and uncertainty intervals. FT01–FT03 remain on hold for independent evidence. FT04 currently supports no advantage claim on the small benchmark.", y)
    y = section(c, "4  /  Review and publish", "Ask domain experts to review units, thresholds and assumptions. Reconcile source rights, preregistration, code and data hashes. Obtain independent field evidence before making agronomic, causal or quantum advantage claims. Current synthetic runs support software checks.", y)
    y = diagram(c, ["Consent and protocol", "Independent data", "Blocked evaluation"], y, "Research sequence")
    finish(c, y, "Supporting material  /  docs/research/experiment_protocol.md and task_list_v7.md")
    y = heading(c, 2, "Other project work", "Local non-HALO software checks pass. Independent evidence and production operations remain open.")
    y = section(c, "Reserved implementation", "Implement HALO milestones M0-M7 under farm_twin/halo as the owner. Use the existing checklist and fallback interface. Run the optional environment and diagnostic tests before promotion.", y)
    y = section(c, "Engineering evidence", "Persistent study dispatch, lease-fenced recovery, role isolation, controller replay and settlement recourse have local tests. Native wheat yield, irrigation and canopy checks pass their original reference tolerances. The native engine remains experimental. Full-package type checking passes.", y)
    y = section(c, "External access and operations", "Provide surveyed boundaries, soil and weather measurements, sourced prices, permissive model weights and provider credentials where required. Select production identity, secret management, retention and scanning policies. Arrange an isolated restore exercise and security review with the operator.", y)
    y = section(c, "Acceptance", "The latest Python suite passed 360 tests with 17 HALO skips. Record independent field validation when evidence is available. Provision production credentials and run deployment security review. Test destructive rollback only in an isolated database.", y)
    y = diagram(c, ["Assign owners", "Implement and verify", "Review evidence"], y, "Completion sequence")
    finish(c, y, "Supporting material  /  docs/research/implementation_audit_v8.md and task_list_v7.md")
    c.save()
    print(OUT)


if __name__ == "__main__":
    main()
