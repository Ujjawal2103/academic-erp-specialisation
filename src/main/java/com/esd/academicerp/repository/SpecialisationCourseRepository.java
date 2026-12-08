package com.esd.academicerp.repository;

import com.esd.academicerp.entity.Course;
import com.esd.academicerp.entity.SpecialisationCourse;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.util.List;
import java.util.Optional;

public interface SpecialisationCourseRepository extends JpaRepository<SpecialisationCourse, Long> {

    @Query("select sc.course from SpecialisationCourse sc "
            + "where sc.specialisation.id = :specId order by sc.course.courseCode")
    List<Course> findCoursesBySpecialisationId(@Param("specId") Long specId);

    boolean existsBySpecialisation_IdAndCourse_Id(Long specialisationId, Long courseId);

    Optional<SpecialisationCourse> findBySpecialisation_IdAndCourse_Id(Long specialisationId, Long courseId);

    long countBySpecialisation_Id(Long specialisationId);

    /** [specialisationId, numberOfCourses] rows, used to show the course count in the list page. */
    @Query("select sc.specialisation.id, count(sc) from SpecialisationCourse sc group by sc.specialisation.id")
    List<Object[]> countCoursesPerSpecialisation();
}
