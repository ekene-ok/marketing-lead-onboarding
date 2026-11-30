-- Each new rep's first 90 days: how many leads they worked, how fast, and what came of them
SELECT r.rep, r.team, r.business, r.wave, r.hired,
       r.hired >= DATE '2026-04-01'                                              AS hired_after_launch,
       r.trained, r.knowledge_check,
       COUNT(*)                                                                  AS leads,
       AVG(CASE WHEN l.hours_to_first_touch <= 24 THEN 1.0 ELSE 0 END)           AS share_worked_within_a_day,
       AVG(CASE WHEN NOT l.worked THEN 1.0 ELSE 0 END)                           AS share_never_worked,
       100 * AVG(CASE WHEN l.opportunity THEN 1.0 ELSE 0 END)                    AS opportunities_per_100_leads,
       SUM(CASE WHEN l.no_reason THEN 1 ELSE 0 END) * 1.0
           / NULLIF(SUM(CASE WHEN l.disqualified THEN 1 ELSE 0 END), 0)          AS share_disqualified_no_reason
FROM reps r JOIN leads l USING (rep)
GROUP BY ALL
ORDER BY r.team, r.hired;
