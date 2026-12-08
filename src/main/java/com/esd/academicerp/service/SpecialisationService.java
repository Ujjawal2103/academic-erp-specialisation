package com.esd.academicerp.service;

import com.esd.academicerp.dto.CourseResponse;
import com.esd.academicerp.dto.SpecialisationRequest;
import com.esd.academicerp.dto.SpecialisationResponse;
import com.esd.academicerp.entity.Course;
import com.esd.academicerp.entity.Specialisation;
import com.esd.academicerp.entity.SpecialisationCourse;
import com.esd.academicerp.exception.BusinessRuleException;
import com.esd.academicerp.exception.DuplicateResourceException;
import com.esd.academicerp.exception.ResourceNotFoundException;
import com.esd.academicerp.repository.CourseRepository;
import com.esd.academicerp.repository.SpecialisationCourseRepository;
import com.esd.academicerp.repository.SpecialisationRepository;
import org.springframework.data.domain.Sort;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

/** Business logic for use case 2.1 : Course Specialisation CRUD. */
@Service
public class SpecialisationService {

    private final SpecialisationRepository specialisationRepository;
    private final CourseRepository courseRepository;
    private final SpecialisationCourseRepository linkRepository;

    public SpecialisationService(SpecialisationRepository specialisationRepository,
                                 CourseRepository courseRepository,
                                 SpecialisationCourseRepository linkRepository) {
        this.specialisationRepository = specialisationRepository;
        this.courseRepository = courseRepository;
        this.linkRepository = linkRepository;
    }

    // ------------------------------------------------------------------ READ

    @Transactional(readOnly = true)
    public List<SpecialisationResponse> list(String query) {
        Sort sort = Sort.by(Sort.Direction.ASC, "name");
        List<Specialisation> specialisations;
        if (query == null || query.isBlank()) {
            specialisations = specialisationRepository.findAll(sort);
        } else {
            String q = query.trim();
            specialisations = specialisationRepository
                    .findByCodeContainingIgnoreCaseOrNameContainingIgnoreCase(q, q, sort);
        }

        Map<Long, Long> counts = new HashMap<>();
        for (Object[] row : linkRepository.countCoursesPerSpecialisation()) {
            counts.put(((Number) row[0]).longValue(), ((Number) row[1]).longValue());
        }
        return specialisations.stream()
                .map(s -> SpecialisationResponse.from(s, counts.getOrDefault(s.getId(), 0L)))
                .toList();
    }

    @Transactional(readOnly = true)
    public SpecialisationResponse get(Long id) {
        Specialisation s = findOrThrow(id);
        return SpecialisationResponse.from(s, linkRepository.countBySpecialisation_Id(id));
    }

    /** All courses registered under the specialisation. */
    @Transactional(readOnly = true)
    public List<CourseResponse> listCourses(Long id) {
        findOrThrow(id);
        return linkRepository.findCoursesBySpecialisationId(id).stream().map(CourseResponse::from).toList();
    }

    /** Courses that can still be added to the specialisation. */
    @Transactional(readOnly = true)
    public List<CourseResponse> listAvailableCourses(Long id) {
        findOrThrow(id);
        return courseRepository.findNotInSpecialisation(id).stream().map(CourseResponse::from).toList();
    }

    // ---------------------------------------------------------------- CREATE

    @Transactional
    public SpecialisationResponse create(SpecialisationRequest request) {
        String code = normaliseCode(request.code());
        if (specialisationRepository.existsByCodeIgnoreCase(code)) {
            throw new DuplicateResourceException("A specialisation with code '" + code + "' already exists");
        }
        Specialisation s = new Specialisation();
        apply(s, request, code);
        Specialisation saved = specialisationRepository.save(s);
        return SpecialisationResponse.from(saved, 0L);
    }

    // ---------------------------------------------------------------- UPDATE

    @Transactional
    public SpecialisationResponse update(Long id, SpecialisationRequest request) {
        Specialisation s = findOrThrow(id);
        String code = normaliseCode(request.code());
        if (specialisationRepository.existsByCodeIgnoreCaseAndIdNot(code, id)) {
            throw new DuplicateResourceException("Another specialisation already uses the code '" + code + "'");
        }
        apply(s, request, code);
        Specialisation saved = specialisationRepository.save(s);
        return SpecialisationResponse.from(saved, linkRepository.countBySpecialisation_Id(id));
    }

    // ---------------------------------------------------------------- DELETE

    /**
     * Business rule: a specialisation that still has courses registered under it cannot be deleted.
     * (To change to "cascade delete the links" instead, delete the links here before deleting the row.)
     */
    @Transactional
    public void delete(Long id) {
        Specialisation s = findOrThrow(id);
        long courseCount = linkRepository.countBySpecialisation_Id(id);
        if (courseCount > 0) {
            throw new BusinessRuleException("Cannot delete '" + s.getName() + "': " + courseCount
                    + " course(s) are still registered under it. Remove those courses first.");
        }
        specialisationRepository.delete(s);
    }

    // -------------------------------------------- COURSES UNDER A SPECIALISATION

    @Transactional
    public void addCourse(Long specialisationId, Long courseId) {
        Specialisation s = findOrThrow(specialisationId);
        Course c = courseRepository.findById(courseId)
                .orElseThrow(() -> new ResourceNotFoundException("Course with id " + courseId + " does not exist"));
        if (linkRepository.existsBySpecialisation_IdAndCourse_Id(specialisationId, courseId)) {
            throw new DuplicateResourceException("Course " + c.getCourseCode()
                    + " is already registered under '" + s.getName() + "'");
        }
        linkRepository.save(new SpecialisationCourse(s, c));
    }

    @Transactional
    public void removeCourse(Long specialisationId, Long courseId) {
        findOrThrow(specialisationId);
        SpecialisationCourse link = linkRepository
                .findBySpecialisation_IdAndCourse_Id(specialisationId, courseId)
                .orElseThrow(() -> new ResourceNotFoundException(
                        "That course is not registered under this specialisation"));
        linkRepository.delete(link);
    }

    // --------------------------------------------------------------- helpers

    private Specialisation findOrThrow(Long id) {
        return specialisationRepository.findById(id)
                .orElseThrow(() -> new ResourceNotFoundException("Specialisation with id " + id + " not found"));
    }

    private static String normaliseCode(String code) {
        return code.trim().toUpperCase(Locale.ROOT);
    }

    private static void apply(Specialisation s, SpecialisationRequest r, String code) {
        s.setCode(code);
        s.setName(r.name().trim());
        String description = r.description() == null ? null : r.description().trim();
        s.setDescription(description == null || description.isEmpty() ? null : description);
        s.setYear(r.year());
        s.setCreditsRequired(r.creditsRequired());
    }
}
