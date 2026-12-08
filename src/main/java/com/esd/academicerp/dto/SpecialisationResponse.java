package com.esd.academicerp.dto;

import com.esd.academicerp.entity.Specialisation;

public record SpecialisationResponse(
        Long id,
        String code,
        String name,
        String description,
        Integer year,
        Integer creditsRequired,
        long courseCount
) {
    public static SpecialisationResponse from(Specialisation s, long courseCount) {
        return new SpecialisationResponse(s.getId(), s.getCode(), s.getName(), s.getDescription(),
                s.getYear(), s.getCreditsRequired(), courseCount);
    }
}
