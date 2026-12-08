package com.esd.academicerp.entity;

import jakarta.persistence.*;

/** Association entity: a course registered under a specialisation (Specialisation_Course table). */
@Entity
@Table(name = "specialisation_course")
public class SpecialisationCourse {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "specialisation_id", nullable = false)
    private Specialisation specialisation;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "course_id", nullable = false)
    private Course course;

    protected SpecialisationCourse() {
    }

    public SpecialisationCourse(Specialisation specialisation, Course course) {
        this.specialisation = specialisation;
        this.course = course;
    }

    public Long getId() { return id; }
    public Specialisation getSpecialisation() { return specialisation; }
    public Course getCourse() { return course; }
}
