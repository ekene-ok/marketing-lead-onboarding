-- Do trained reps who scored higher on the knowledge check work leads faster?
SELECT CASE WHEN knowledge_check >= 9 THEN '9 or 10' WHEN knowledge_check = 8 THEN '8' ELSE '7 or less' END AS score,
       COUNT(*)                                       AS reps,
       ROUND(AVG(share_worked_within_a_day), 3)       AS share_worked_within_a_day
FROM rep_first_90_days
WHERE trained
GROUP BY score
ORDER BY score;
