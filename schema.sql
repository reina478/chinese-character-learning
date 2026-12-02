-- Proposed PostgreSQL schema; not connected to the prototype.
CREATE TABLE learners (id uuid PRIMARY KEY, created_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE characters (id text PRIMARY KEY, glyph text NOT NULL, answer_key jsonb NOT NULL);
CREATE TABLE sessions (id uuid PRIMARY KEY, learner_id uuid NOT NULL REFERENCES learners(id), mode text NOT NULL CHECK (mode IN ('Learning','Test','Review','Quiz')), started_at timestamptz NOT NULL DEFAULT now());
CREATE TABLE responses (id uuid PRIMARY KEY, session_id uuid NOT NULL REFERENCES sessions(id), character_id text NOT NULL REFERENCES characters(id), position integer NOT NULL CHECK(position>=0), response text NOT NULL, correct boolean, elapsed_seconds double precision CHECK(elapsed_seconds>=0), revealed boolean NOT NULL DEFAULT false, recorded_at timestamptz NOT NULL DEFAULT now(), UNIQUE(session_id,position));
CREATE TABLE review_schedule (learner_id uuid REFERENCES learners(id), character_id text REFERENCES characters(id), streak integer NOT NULL CHECK(streak>=0), due_at timestamptz NOT NULL, PRIMARY KEY(learner_id,character_id));
