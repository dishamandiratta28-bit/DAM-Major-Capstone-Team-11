-- Stage 2: populate normalised tables from staging table stg_raw
INSERT INTO users SELECT user_id, gender, sexual_orientation, age, height_cm, weight_kg,
  body_type, zodiac_sign, location_type, income_bracket, education_level, relationship_intent FROM stg_raw;

INSERT INTO profile SELECT user_id, profile_pics_count, bio_length FROM stg_raw;

INSERT INTO activity SELECT user_id, app_usage_time_min, app_usage_time_label, swipe_right_ratio,
  swipe_right_label, likes_received, mutual_matches, message_sent_count, emoji_usage_rate,
  last_active_hour, swipe_time_of_day FROM stg_raw;

-- Business grouping of the 10 raw outcomes
INSERT INTO outcomes
SELECT user_id, match_outcome,
  CASE match_outcome
    WHEN 'Date Happened'        THEN 'Success'
    WHEN 'Relationship Formed'  THEN 'Success'
    WHEN 'Mutual Match'         THEN 'Connection'
    WHEN 'Instant Match'        THEN 'Connection'
    WHEN 'Ghosted'              THEN 'Friction'
    WHEN 'Chat Ignored'         THEN 'Friction'
    WHEN 'Blocked'              THEN 'Friction'
    WHEN 'Catfished'            THEN 'Friction'
    ELSE 'No Connection'
  END
FROM stg_raw;

-- Explode comma-separated interest_tags into one row per (user, interest)
WITH RECURSIVE split(user_id, tag, rest) AS (
  SELECT user_id, '', interest_tags || ',' FROM stg_raw
  UNION ALL
  SELECT user_id, TRIM(SUBSTR(rest, 1, INSTR(rest, ',') - 1)), SUBSTR(rest, INSTR(rest, ',') + 1)
  FROM split WHERE rest <> ''
)
INSERT OR IGNORE INTO interests SELECT user_id, tag FROM split WHERE tag <> '';

CREATE INDEX idx_outcomes_group ON outcomes(outcome_group);
CREATE INDEX idx_interests_tag  ON interests(interest);

CREATE VIEW v_user_360 AS
SELECT u.*, p.profile_pics_count, p.bio_length,
  a.app_usage_time_min, a.app_usage_time_label, a.swipe_right_ratio, a.swipe_right_label,
  a.likes_received, a.mutual_matches, a.message_sent_count, a.emoji_usage_rate,
  a.last_active_hour, a.swipe_time_of_day,
  o.match_outcome, o.outcome_group,
  CASE WHEN o.outcome_group = 'Success'  THEN 1 ELSE 0 END AS is_success,
  CASE WHEN o.outcome_group = 'Friction' THEN 1 ELSE 0 END AS is_friction,
  a.mutual_matches * 1.0 / NULLIF(a.likes_received, 0)      AS match_rate,
  a.message_sent_count * 1.0 / NULLIF(a.mutual_matches, 0)  AS msgs_per_match,
  CASE WHEN u.age < 25 THEN '18-24' WHEN u.age < 35 THEN '25-34' WHEN u.age < 45 THEN '35-44'
       WHEN u.age < 55 THEN '45-54' ELSE '55+' END AS age_band,
  CASE WHEN p.bio_length < 100 THEN 'Short (<100)' WHEN p.bio_length < 300 THEN 'Medium (100-299)'
       ELSE 'Long (300+)' END AS bio_band,
  CASE WHEN p.profile_pics_count <= 2 THEN '0-2 pics' WHEN p.profile_pics_count <= 4 THEN '3-4 pics'
       ELSE '5-6 pics' END AS pics_band
FROM users u
JOIN profile  p ON p.user_id = u.user_id
JOIN activity a ON a.user_id = u.user_id
JOIN outcomes o ON o.user_id = u.user_id;
