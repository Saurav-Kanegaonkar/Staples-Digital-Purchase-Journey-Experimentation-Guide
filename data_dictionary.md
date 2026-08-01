# Data Dictionary

All files are synthetic and generated deterministically by `scripts/build_workbench.py`.

| Table | Grain | Purpose |
|---|---|---|
| `sessions.csv` | one visit | Channel, segment, assignment, and purchase outcome |
| `journey_events.csv` | one event | Purchase-funnel instrumentation coverage |
| `orders.csv` | one purchase | Revenue and basket guardrail outcomes |
| `experiment_assignments.csv` | one assignment | Eligibility/exposure reconciliation |
| `experiment_registry.csv` | one variant | Primary metric and planned effect metadata |

`session_id` connects all event, assignment, and order evidence. `converted` is 1 only when a corresponding synthetic purchase event/order is created.
