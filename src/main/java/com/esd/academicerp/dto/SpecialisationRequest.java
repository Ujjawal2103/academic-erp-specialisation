package com.esd.academicerp.dto;

import jakarta.validation.constraints.*;

/** Payload for create / update of a specialisation. All validation rules live here. */
public record SpecialisationRequest(

        @NotNull(message = "Code is required")
        @Pattern(regexp = "^[A-Za-z0-9_-]{2,20}$",
                message = "Code is required: 2-20 characters, letters, digits, '-' or '_' only")
        String code,

        @NotBlank(message = "Name is required")
        @Size(max = 100, message = "Name must be at most 100 characters")
        String name,

        @Size(max = 1000, message = "Description must be at most 1000 characters")
        String description,

        @NotNull(message = "Year is required")
        @Min(value = 1, message = "Year must be between 1 and 5")
        @Max(value = 5, message = "Year must be between 1 and 5")
        Integer year,

        @NotNull(message = "Credits required is mandatory")
        @Min(value = 1, message = "Credits required must be between 1 and 200")
        @Max(value = 200, message = "Credits required must be between 1 and 200")
        Integer creditsRequired
) {
}
