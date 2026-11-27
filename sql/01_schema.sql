-- Stage 2: relational schema (normalised from the flat Kaggle file)
DROP VIEW  IF EXISTS v_user_360;
DROP TABLE IF EXISTS interests;
DROP TABLE IF EXISTS outcomes;
DROP TABLE IF EXISTS activity;
DROP TABLE IF EXISTS profile;
DROP TABLE IF EXISTS users;

CREATE TABLE users (
  user_id INTEGER PRIMARY KEY,
  gender TEXT, sexual_orientation TEXT, age INTEGER, height_cm INTEGER, weight_kg REAL,
  body_type TEXT, zodiac_sign TEXT, location_type TEXT, income_bracket TEXT,
  education_level TEXT, relationship_intent TEXT
);
CREATE TABLE profile (
  user_id INTEGER PRIMARY KEY REFERENCES users(user_id),
  profile_pics_count INTEGER, bio_length INTEGER
);
CREATE TABLE activity (
  user_id INTEGER PRIMARY KEY REFERENCES users(user_id),
  app_usage_time_min INTEGER, app_usage_time_label TEXT,
  swipe_right_ratio REAL, swipe_right_label TEXT,
  likes_received INTEGER, mutual_matches INTEGER, message_sent_count INTEGER,
  emoji_usage_rate REAL, last_active_hour INTEGER, swipe_time_of_day TEXT
);
CREATE TABLE interests (
  user_id INTEGER REFERENCES users(user_id),
  interest TEXT,
  PRIMARY KEY (user_id, interest)
);
CREATE TABLE outcomes (
  user_id INTEGER PRIMARY KEY REFERENCES users(user_id),
  match_outcome TEXT,
  outcome_group TEXT   -- Success | Connection | Friction | No Connection
);
