"""Generate synthetic, source-style commerce data and reproducible outputs.

The synthetic labels and values model a measurement design; they are not Staples data.
"""
from __future__ import annotations

import csv
import random
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA, OUT, IMAGES = ROOT / "data", ROOT / "analysis" / "outputs", ROOT / "docs" / "images"
RNG = random.Random(241)

def write_csv(name, fields, rows):
    with (DATA / name).open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader(); writer.writerows(rows)

def svg_chart(path, title, labels, values, suffix="%"):
    width, height, left, bottom = 900, 460, 95, 85
    maxv = max(values) * 1.18
    bars = []
    for i, (label, value) in enumerate(zip(labels, values)):
        x = left + i * 180; h = (value / maxv) * 280; y = 360 - h
        bars.append(f'<rect x="{x}" y="{y:.1f}" width="110" height="{h:.1f}" rx="8" fill="#1261A0"/>')
        bars.append(f'<text x="{x+55}" y="{y-12:.1f}" text-anchor="middle" class="value">{value:.1f}{suffix}</text>')
        bars.append(f'<text x="{x+55}" y="395" text-anchor="middle" class="label">{label}</text>')
    content = f'''<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">
<style>.title{{font:700 25px Arial;fill:#102A43}}.sub{{font:15px Arial;fill:#627D98}}.label{{font:14px Arial;fill:#486581}}.value{{font:700 16px Arial;fill:#102A43}}.axis{{stroke:#D9E2EC;stroke-width:2}}</style>
<rect width="100%" height="100%" fill="#F7FAFC"/><text x="{left}" y="48" class="title">{title}</text><text x="{left}" y="75" class="sub">Synthetic measurement output — directional decision evidence</text><line x1="{left}" y1="360" x2="830" y2="360" class="axis"/>{''.join(bars)}
</svg>'''
    path.write_text(content)

def main():
    for p in (DATA, OUT, IMAGES): p.mkdir(parents=True, exist_ok=True)
    sessions, events, orders, assignments, experiments = [], [], [], [], []
    segments = [("B2C", .63), ("B2B", .37)]
    channels = ["Web", "App"]
    variants = [("checkout_clarity", "Control", .0), ("checkout_clarity", "Treatment", .028), ("delivery_promise", "Control", .0), ("delivery_promise", "Treatment", .017)]
    for exp_id, (experiment, variant, expected) in enumerate(variants, 1):
        experiments.append({"experiment_id": exp_id, "experiment_name": experiment, "primary_metric": "purchase_conversion", "guardrail": "average_order_value", "variant": variant, "planned_days": 21, "expected_effect_pp": expected * 100})
    for n in range(1, 2401):
        segment = "B2B" if RNG.random() < .37 else "B2C"; channel = RNG.choice(channels)
        experiment_id = 1 if n <= 1200 else 3
        variant = "Treatment" if (n % 2 == 0) else "Control"
        base = .126 if channel == "Web" else .153
        if segment == "B2B": base -= .013
        uplift = (.028 if experiment_id == 1 else .017) if variant == "Treatment" else 0
        converted = RNG.random() < base + uplift
        session_id = f"S{n:05d}"; date = f"2026-06-{(n%28)+1:02d}"
        sessions.append({"session_id":session_id,"session_date":date,"customer_segment":segment,"channel":channel,"experiment_id":experiment_id,"variant":variant,"device":"Mobile" if RNG.random()<.57 else "Desktop","converted":int(converted)})
        steps = ["product_view", "add_to_cart", "checkout_start"] + (["purchase"] if converted else [])
        for step in steps:
            events.append({"event_id":f"E{len(events)+1:06d}","session_id":session_id,"event_date":date,"event_name":step,"channel":channel,"customer_segment":segment,"experiment_id":experiment_id,"variant":variant})
        if converted:
            amount = round(max(18, RNG.gauss(78 if segment=="B2C" else 185, 26)),2)
            orders.append({"order_id":f"O{len(orders)+1:05d}","session_id":session_id,"order_date":date,"customer_segment":segment,"channel":channel,"revenue":amount,"items":RNG.randint(1,6)})
        assignments.append({"assignment_id":f"A{n:05d}","session_id":session_id,"experiment_id":experiment_id,"variant":variant,"assigned_at":date,"exposure_logged":1,"eligible":1})
    write_csv("sessions.csv", list(sessions[0]), sessions); write_csv("journey_events.csv", list(events[0]), events)
    write_csv("orders.csv", list(orders[0]), orders); write_csv("experiment_assignments.csv", list(assignments[0]), assignments)
    write_csv("experiment_registry.csv", list(experiments[0]), experiments)
    summary = defaultdict(lambda:[0,0,0.0])
    for row in sessions: summary[(row["experiment_id"], row["variant"], row["customer_segment"], row["channel"])][0]+=1; summary[(row["experiment_id"], row["variant"], row["customer_segment"], row["channel"])][1]+=row["converted"]
    revenue_by_session = {r["session_id"]: float(r["revenue"]) for r in orders}
    for s in sessions: summary[(s["experiment_id"],s["variant"],s["customer_segment"],s["channel"])][2]+=revenue_by_session.get(s["session_id"],0)
    rows=[]
    for key, v in sorted(summary.items()): rows.append({"experiment_id":key[0],"variant":key[1],"segment":key[2],"channel":key[3],"sessions":v[0],"purchases":v[1],"conversion_rate":round(100*v[1]/v[0],2),"revenue_per_visitor":round(v[2]/v[0],2)})
    with (OUT/"experiment_segment_readout.csv").open("w",newline="") as f: csv.DictWriter(f,fieldnames=list(rows[0])).writeheader(); csv.DictWriter(f,fieldnames=list(rows[0])).writerows(rows)
    control = [r for r in rows if r["variant"]=="Control"]; treatment = [r for r in rows if r["variant"]=="Treatment"]
    c_rate=sum(r["purchases"] for r in control)/sum(r["sessions"] for r in control)*100; t_rate=sum(r["purchases"] for r in treatment)/sum(r["sessions"] for r in treatment)*100
    svg_chart(IMAGES/"experiment-conversion-lift.svg", "Purchase conversion: treatment versus control", ["Control", "Treatment"], [c_rate,t_rate])
    step_totals=defaultdict(set)
    for event in events: step_totals[event["event_name"]].add(event["session_id"])
    funnel=[len(step_totals[x])/len(sessions)*100 for x in ["product_view","add_to_cart","checkout_start","purchase"]]
    svg_chart(IMAGES/"journey-funnel.svg", "Purchase journey completion", ["Product view","Add to cart","Checkout","Purchase"], funnel)
    findings = f"""# Executive Findings\n\n## What the simulated measurement readout shows\n\n- Treatment conversion was **{t_rate:.1f}%** versus **{c_rate:.1f}%** for control across 2,400 assigned sessions. This is directional synthetic evidence, not a claim about a live retailer.\n- The largest journey loss occurs before checkout start; product-view-to-cart completion is the first diagnostic to inspect by Web/App and B2C/B2B segment.\n- The schema retains assignment, exposure, event, and order identifiers, allowing QA checks before a decision readout.\n\n## Recommended operating decisions\n\n1. Require exposure logging and an assignment reconciliation before every experiment readout; halt interpretation when unmatched assignment rate exceeds 1%.\n2. Prioritize checkout-clarity treatments for the weakest segment-channel pair, while using AOV and revenue per visitor as guardrails.\n3. Publish the segment-level readout weekly so Product Management and Digital Experience can see lift, sample size, and data freshness without a bespoke request.\n\n## Caveat\n\nSynthetic data supports the workflow demonstration only. Statistical inference, production Adobe Analytics instrumentation, and real customer effects require live validated sources.\n"""
    (OUT/"measurement_summary.md").write_text(findings)

if __name__ == "__main__": main()
