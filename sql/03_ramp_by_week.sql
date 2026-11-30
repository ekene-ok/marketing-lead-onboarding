-- Share of leads worked within a day, by week since the rep started, for trained and untrained new reps
SELECT l.tenure_week,
       CASE WHEN r.trained THEN 'Trained' ELSE 'Not trained' END                AS reps,
       COUNT(*)                                                                  AS leads,
       ROUND(AVG(CASE WHEN l.hours_to_first_touch <= 24 THEN 1.0 ELSE 0 END), 3) AS share_worked_within_a_day
FROM leads l JOIN reps r USING (rep)
WHERE l.tenure_week <= 13
GROUP BY ALL
ORDER BY reps, l.tenure_week;
