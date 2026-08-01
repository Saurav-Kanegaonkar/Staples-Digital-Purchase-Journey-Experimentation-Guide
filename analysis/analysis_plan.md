# Analysis Plan

## Decision

Decide whether a purchase-journey treatment should advance by comparing conversion lift with revenue-per-visitor and segment guardrails.

## Measurement design

Join eligible assignment records to sessions, then connect event progression and orders using `session_id`. Slice every readout by B2C/B2B and Web/App before interpreting an aggregate.

## EDA and QA coverage

- Volume: assignment and session counts by variant.
- Distribution: conversion and revenue-per-visitor by segment/channel.
- Funnel: product view → cart → checkout → purchase.
- Quality: unmatched assignments, missing exposure, duplicate orders, and impossible event ordering.
- Limits: synthetic sample; no p-values or production telemetry claims.
