package com.eduai.audit;

import jakarta.persistence.*;
import java.time.Instant;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

/** Audit record of a generated document. Stores only the student pseudonym (no PII). */
@Entity
@Table(name = "audit_event", uniqueConstraints = @UniqueConstraint(columnNames = "eventId"))
@Getter @Setter @NoArgsConstructor
public class AuditEvent {
    @Id @GeneratedValue private Long id;
    @Column(nullable = false) private String eventId;   // idempotency key
    @Column(nullable = false) private String studentRef;
    private String kind;
    private boolean grounded;
    private Instant occurredAt;
    private Instant receivedAt;
}
