# Project Discovery Brief

## JD pain point and stakeholder workflow

Product Management and Digital Experience partners need trustworthy, self-service evidence for Web/App purchase-journey changes across B2C and B2B customers. The core workflow is: define experiment eligibility and guardrails, verify collection, diagnose the funnel by segment/channel, then make a rollout or follow-up decision.

## Decision supported

Whether a purchase-journey experience treatment should advance, hold for instrumentation repair, or receive segment-specific iteration.

## Data-generating process

A seeded generator creates 2,400 sessions split across two experiment families, variants, customer segments, and channels. Each session produces ordered journey events; converted sessions create orders. Assignment records allow reconciliation and the registry documents primary/guardrail metrics.

## Data choice and assumptions

Synthetic data is used because the relevant clickstream, experiment, and order sources are private. Values are deliberately labeled synthetic; no values are attributed to Staples. The design assumes stable session identity and randomized variant assignment, both of which must be verified in production.

## Artifact alternatives considered

A generic dashboard would visualize results but underserve the JD’s experiment-method and robust-measurement emphasis. A written memo alone would not make the data process inspectable. This focused analytics guide is stronger because it pairs source-style tables, executable generation, SQL QA, clear findings, and rendered evidence.

## Selected artifact

Tier 2 digital purchase-journey experimentation analytics guide: a compact, reproducible decision workbench rather than a production application.
