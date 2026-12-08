package com.esd.academicerp.repository;

import com.esd.academicerp.entity.Specialisation;
import org.springframework.data.domain.Sort;
import org.springframework.data.jpa.repository.JpaRepository;

import java.util.List;

public interface SpecialisationRepository extends JpaRepository<Specialisation, Long> {

    boolean existsByCodeIgnoreCase(String code);

    boolean existsByCodeIgnoreCaseAndIdNot(String code, Long id);

    List<Specialisation> findByCodeContainingIgnoreCaseOrNameContainingIgnoreCase(String code, String name, Sort sort);
}
