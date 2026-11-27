-- Analysis queries. Each block starts with "-- name: <id>" and is run by notebooks/01.

-- name: q1_funnel
SELECT outcome_group, match_outcome, COUNT(*) AS users,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 2) AS pct_of_users
FROM outcomes
GROUP BY outcome_group, match_outcome
ORDER BY outcome_group, users DESC;

-- name: q2_group_by_gender
SELECT gender, COUNT(*) AS users,
       ROUND(100.0 * AVG(is_success), 2)  AS success_pct,
       ROUND(100.0 * AVG(is_friction), 2) AS friction_pct
FROM v_user_360
GROUP BY gender
ORDER BY success_pct DESC;

-- name: q3_profile_quality
SELECT pics_band, bio_band, COUNT(*) AS users,
       ROUND(100.0 * AVG(is_success), 2)  AS success_pct,
       ROUND(100.0 * AVG(is_friction), 2) AS friction_pct
FROM v_user_360
GROUP BY pics_band, bio_band
ORDER BY pics_band, bio_band;

-- name: q4_match_rate_deciles
WITH ranked AS (
  SELECT user_id, is_success, is_friction, match_rate,
         NTILE(10) OVER (ORDER BY match_rate) AS match_rate_decile
  FROM v_user_360 WHERE match_rate IS NOT NULL
)
SELECT match_rate_decile, COUNT(*) AS users, ROUND(AVG(match_rate), 3) AS avg_match_rate,
       ROUND(100.0 * AVG(is_success), 2) AS success_pct,
       ROUND(100.0 * AVG(is_friction), 2) AS friction_pct
FROM ranked GROUP BY match_rate_decile ORDER BY match_rate_decile;

-- name: q5_interest_success
SELECT i.interest, COUNT(*) AS users,
       ROUND(100.0 * AVG(o.outcome_group = 'Success'), 2)  AS success_pct,
       ROUND(100.0 * AVG(o.outcome_group = 'Friction'), 2) AS friction_pct
FROM interests i JOIN outcomes o ON o.user_id = i.user_id
GROUP BY i.interest
HAVING COUNT(*) >= 1000
ORDER BY success_pct DESC;

-- name: q6_location_rank_within_intent
WITH seg AS (
  SELECT relationship_intent, location_type, COUNT(*) AS users, AVG(is_success) AS success_rate
  FROM v_user_360 GROUP BY relationship_intent, location_type
)
SELECT relationship_intent, location_type, users, ROUND(100 * success_rate, 2) AS success_pct,
       RANK() OVER (PARTITION BY relationship_intent ORDER BY success_rate DESC) AS rank_in_intent
FROM seg
ORDER BY relationship_intent, rank_in_intent;

-- name: q7_time_of_day_friction
SELECT swipe_time_of_day, COUNT(*) AS users,
       ROUND(100.0 * AVG(is_success), 2)  AS success_pct,
       ROUND(100.0 * AVG(is_friction), 2) AS friction_pct
FROM v_user_360 GROUP BY swipe_time_of_day ORDER BY friction_pct DESC;

-- name: q8_engagement_vs_outcome_group
SELECT outcome_group, COUNT(*) AS users,
       ROUND(AVG(app_usage_time_min), 1) AS avg_minutes,
       ROUND(AVG(swipe_right_ratio), 3)  AS avg_swipe_right,
       ROUND(AVG(likes_received), 1)     AS avg_likes,
       ROUND(AVG(mutual_matches), 2)     AS avg_matches,
       ROUND(AVG(message_sent_count), 1) AS avg_messages,
       ROUND(AVG(bio_length), 1)         AS avg_bio_len,
       ROUND(AVG(profile_pics_count), 2) AS avg_pics
FROM v_user_360 GROUP BY outcome_group;

-- name: q9_data_quality
SELECT COUNT(*) AS rows_total,
       SUM(age IS NULL OR height_cm IS NULL OR weight_kg IS NULL) AS null_demographics,
       SUM(mutual_matches > likes_received) AS matches_exceed_likes,
       SUM(likes_received = 0) AS zero_likes,
       SUM(mutual_matches = 0) AS zero_matches,
       MIN(age) AS min_age, MAX(age) AS max_age
FROM v_user_360;
