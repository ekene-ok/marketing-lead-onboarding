-- The four groups behind the comparison: rollout wave x hired before or after the 1 April 2026 launch
SELECT wave,
       hired_after_launch,
       COUNT(*)                                      AS reps,
       ROUND(AVG(share_worked_within_a_day), 3)      AS share_worked_within_a_day,
       ROUND(AVG(share_never_worked), 3)             AS share_never_worked,
       ROUND(AVG(opportunities_per_100_leads), 2)    AS opportunities_per_100_leads,
       ROUND(AVG(share_disqualified_no_reason), 3)   AS share_disqualified_no_reason
FROM rep_first_90_days
GROUP BY wave, hired_after_launch
ORDER BY wave, hired_after_launch;
