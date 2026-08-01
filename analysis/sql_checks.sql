-- Reproducible measurement QA checks (run in any SQL engine after loading data/ CSVs).
-- 1. Every eligible assignment should join to one session.
SELECT a.experiment_id, a.variant, COUNT(*) AS assignments,
       SUM(CASE WHEN s.session_id IS NULL THEN 1 ELSE 0 END) AS unmatched_assignments
FROM experiment_assignments a LEFT JOIN sessions s USING (session_id)
WHERE a.eligible = 1 GROUP BY 1,2;

-- 2. Experiment readout with conversion and revenue-per-visitor guardrail.
SELECT s.experiment_id, s.variant, s.customer_segment, s.channel,
       COUNT(*) AS sessions, SUM(s.converted) AS purchases,
       ROUND(100.0 * SUM(s.converted)/COUNT(*),2) AS conversion_rate,
       ROUND(SUM(COALESCE(o.revenue,0))/COUNT(*),2) AS revenue_per_visitor
FROM sessions s LEFT JOIN orders o USING (session_id)
GROUP BY 1,2,3,4 ORDER BY 1,2,3,4;

-- 3. Journey-event coverage by platform and segment.
SELECT channel, customer_segment, event_name, COUNT(DISTINCT session_id) AS sessions
FROM journey_events GROUP BY 1,2,3 ORDER BY 1,2,3;
