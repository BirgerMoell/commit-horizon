SELECT toYYYYMM(created_at) AS month,
  count() AS pushes,
  uniq(actor_login) AS accounts,
  sumIf(push_size, push_size BETWEEN 1 AND 100) AS reported,
  max(created_at) AS latest
FROM github_events
WHERE event_type='PushEvent' AND actor_login!=''
  AND created_at >= '2011-02-01' AND created_at <= now()
GROUP BY month WITH TOTALS ORDER BY month FORMAT JSON
