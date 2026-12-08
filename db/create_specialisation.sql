-- =====================================================================
-- create_specialisation.sql
-- Academic ERP : Use case 2.1  Course Specialisation CRUD
-- Creates the database and the tables needed by this slice.
-- Foreign keys / extra constraints are added in alter_specialisation.sql
-- Run order: create_ -> alter_ -> insert_
-- Target: MySQL 8.0.16+
-- =====================================================================
CREATE DATABASE IF NOT EXISTS academic_erp
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_0900_ai_ci;

USE academic_erp;

-- Course table (owned by the "Course" use cases; only the columns of the shared class diagram)
CREATE TABLE IF NOT EXISTS courses (
    course_id    BIGINT        NOT NULL AUTO_INCREMENT,
    course_code  VARCHAR(20)   NOT NULL,
    name         VARCHAR(150)  NOT NULL,
    description  VARCHAR(1000) NULL,
    year         INT           NOT NULL,
    term         VARCHAR(20)   NOT NULL,
    faculty      VARCHAR(100)  NOT NULL,
    credits      INT           NOT NULL,
    capacity     INT           NOT NULL,
    PRIMARY KEY (course_id)
) ENGINE = InnoDB;

-- Specialisation (Theory & Systems, Data Science ...)
CREATE TABLE IF NOT EXISTS specialisation (
    specialisation_id BIGINT        NOT NULL AUTO_INCREMENT,
    code              VARCHAR(20)   NOT NULL,
    name              VARCHAR(100)  NOT NULL,
    description       VARCHAR(1000) NULL,
    year              INT           NOT NULL,
    credits_required  INT           NOT NULL,
    PRIMARY KEY (specialisation_id)
) ENGINE = InnoDB;

-- Many-to-many resolution table: which courses are registered under which specialisation
CREATE TABLE IF NOT EXISTS specialisation_course (
    id                BIGINT NOT NULL AUTO_INCREMENT,
    specialisation_id BIGINT NOT NULL,
    course_id         BIGINT NOT NULL,
    PRIMARY KEY (id)
) ENGINE = InnoDB;
