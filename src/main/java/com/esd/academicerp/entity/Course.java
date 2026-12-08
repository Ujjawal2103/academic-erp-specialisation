package com.esd.academicerp.entity;

import jakarta.persistence.*;

/**
 * Course (shared class from the Academic-ERP design).
 * In this slice it is READ-ONLY: courses are created/updated by the "Course" use cases (2.2 / 2.3).
 */
@Entity
@Table(name = "courses")
public class Course {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    @Column(name = "course_id")
    private Long id;

    @Column(name = "course_code", nullable = false, unique = true, length = 20)
    private String courseCode;

    @Column(nullable = false, length = 150)
    private String name;

    @Column(length = 1000)
    private String description;

    @Column(nullable = false)
    private Integer year;

    @Column(nullable = false, length = 20)
    private String term;

    @Column(nullable = false, length = 100)
    private String faculty;

    @Column(nullable = false)
    private Integer credits;

    @Column(nullable = false)
    private Integer capacity;

    protected Course() {
    }

    public Long getId() { return id; }
    public String getCourseCode() { return courseCode; }
    public String getName() { return name; }
    public String getDescription() { return description; }
    public Integer getYear() { return year; }
    public String getTerm() { return term; }
    public String getFaculty() { return faculty; }
    public Integer getCredits() { return credits; }
    public Integer getCapacity() { return capacity; }
}
