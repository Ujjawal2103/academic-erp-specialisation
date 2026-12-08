package com.esd.academicerp.dto;

import com.esd.academicerp.entity.Course;

public record CourseResponse(
        Long id,
        String courseCode,
        String name,
        String description,
        Integer year,
        String term,
        String faculty,
        Integer credits,
        Integer capacity
) {
    public static CourseResponse from(Course c) {
        return new CourseResponse(c.getId(), c.getCourseCode(), c.getName(), c.getDescription(),
                c.getYear(), c.getTerm(), c.getFaculty(), c.getCredits(), c.getCapacity());
    }
}
