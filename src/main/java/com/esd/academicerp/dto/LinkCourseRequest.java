package com.esd.academicerp.dto;

import jakarta.validation.constraints.NotNull;

public record LinkCourseRequest(
        @NotNull(message = "Please select a course")
        Long courseId
) {
}
