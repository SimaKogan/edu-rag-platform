package com.eduai.audit;

import jakarta.persistence.*;
import java.time.Instant;
import lombok.Getter;
import lombok.NoArgsConstructor;
import lombok.Setter;

/** Запись аудита генерации документа. Хранит только псевдоним ученика (без ПДн). */
@Entity
@Table(name = "audit_event", uniqueConstraints = @UniqueConstraint(columnNames = "eventId"))
@Getter @Setter @NoArgsConstructor
public class AuditEvent {
    @Id @GeneratedValue private Long id;
    @Column(nullable = false) private String eventId;   // ключ идемпотентности
    @Column(nullable = false) private String studentRef;
    private String kind;
    private boolean grounded;
    private Instant occurredAt;
    private Instant receivedAt;
}
