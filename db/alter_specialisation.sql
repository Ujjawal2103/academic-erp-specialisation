-- =====================================================================
-- alter_specialisation.sql
-- Adds unique keys, foreign keys, indexes and CHECK constraints.
-- Run after create_specialisation.sql
-- =====================================================================
USE academic_erp;

-- ---- courses ----
ALTER TABLE courses
    ADD CONSTRAINT uk_courses_course_code UNIQUE (course_code),
    ADD CONSTRAINT chk_courses_credits    CHECK (credits  > 0),
    ADD CONSTRAINT chk_courses_capacity   CHECK (capacity > 0);

-- ---- specialisation ----
ALTER TABLE specialisation
    ADD CONSTRAINT uk_specialisation_code  UNIQUE (code),
    ADD CONSTRAINT chk_specialisation_year CHECK (year BETWEEN 1 AND 5),
    ADD CONSTRAINT chk_specialisation_cred CHECK (credits_required BETWEEN 1 AND 200);

-- ---- specialisation_course ----
-- A course can be attached to a specialisation only once
ALTER TABLE specialisation_course
    ADD CONSTRAINT uk_spec_course UNIQUE (specialisation_id, course_id);

-- RESTRICT: a specialisation / course that is still linked cannot be deleted silently
ALTER TABLE specialisation_course
    ADD CONSTRAINT fk_spec_course_specialisation
        FOREIGN KEY (specialisation_id) REFERENCES specialisation (specialisation_id)
        ON DELETE RESTRICT ON UPDATE CASCADE,
    ADD CONSTRAINT fk_spec_course_course
        FOREIGN KEY (course_id) REFERENCES courses (course_id)
        ON DELETE RESTRICT ON UPDATE CASCADE;

CREATE INDEX idx_specialisation_name ON specialisation (name);
