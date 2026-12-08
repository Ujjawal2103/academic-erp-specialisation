package com.esd.academicerp.controller;

import com.esd.academicerp.dto.CourseResponse;
import com.esd.academicerp.dto.LinkCourseRequest;
import com.esd.academicerp.dto.SpecialisationRequest;
import com.esd.academicerp.dto.SpecialisationResponse;
import com.esd.academicerp.service.SpecialisationService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;

import java.util.List;

/**
 * REST API for use case 2.1.
 * GET  -> ADMIN and USER      POST / PUT / DELETE -> ADMIN only (enforced in SecurityConfig)
 */
@RestController
@RequestMapping("/api/specialisations")
public class SpecialisationController {

    private final SpecialisationService service;

    public SpecialisationController(SpecialisationService service) {
        this.service = service;
    }

    @GetMapping
    public List<SpecialisationResponse> list(@RequestParam(name = "q", required = false) String q) {
        return service.list(q);
    }

    @GetMapping("/{id}")
    public SpecialisationResponse get(@PathVariable Long id) {
        return service.get(id);
    }

    @PostMapping
    public ResponseEntity<SpecialisationResponse> create(@Valid @RequestBody SpecialisationRequest request) {
        return ResponseEntity.status(HttpStatus.CREATED).body(service.create(request));
    }

    @PutMapping("/{id}")
    public SpecialisationResponse update(@PathVariable Long id, @Valid @RequestBody SpecialisationRequest request) {
        return service.update(id, request);
    }

    @DeleteMapping("/{id}")
    public ResponseEntity<Void> delete(@PathVariable Long id) {
        service.delete(id);
        return ResponseEntity.noContent().build();
    }

    // ---- courses registered under a specialisation ----

    @GetMapping("/{id}/courses")
    public List<CourseResponse> courses(@PathVariable Long id) {
        return service.listCourses(id);
    }

    @GetMapping("/{id}/available-courses")
    public List<CourseResponse> availableCourses(@PathVariable Long id) {
        return service.listAvailableCourses(id);
    }

    @PostMapping("/{id}/courses")
    public ResponseEntity<Void> addCourse(@PathVariable Long id, @Valid @RequestBody LinkCourseRequest request) {
        service.addCourse(id, request.courseId());
        return ResponseEntity.status(HttpStatus.CREATED).build();
    }

    @DeleteMapping("/{id}/courses/{courseId}")
    public ResponseEntity<Void> removeCourse(@PathVariable Long id, @PathVariable Long courseId) {
        service.removeCourse(id, courseId);
        return ResponseEntity.noContent().build();
    }
}
