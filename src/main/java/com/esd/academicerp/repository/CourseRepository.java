package com.esd.academicerp.repository;

import com.esd.academicerp.entity.Course;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.Query;
import org.springframework.data.repository.query.Param;

import java.util.List;

public interface CourseRepository extends JpaRepository<Course, Long> {

    /** Courses that are not yet registered under the given specialisation (used by the "add course" drop-down). */
    @Query("select c from Course c where c.id not in "
            + "(select sc.course.id from SpecialisationCourse sc where sc.specialisation.id = :specId) "
            + "order by c.courseCode")
    List<Course> findNotInSpecialisation(@Param("specId") Long specId);
}
