package com.eduai.audit;

import java.util.List;
import org.springframework.data.domain.Pageable;
import org.springframework.data.jpa.repository.JpaRepository;

public interface AuditRepository extends JpaRepository<AuditEvent, Long> {
    boolean existsByEventId(String eventId);
    long countByGrounded(boolean grounded);
    List<AuditEvent> findByStudentRefOrderByReceivedAtDesc(String studentRef, Pageable p);
    List<AuditEvent> findAllByOrderByReceivedAtDesc(Pageable p);
}
