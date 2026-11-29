package com.eduai.audit;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.time.Instant;
import java.time.OffsetDateTime;
import lombok.RequiredArgsConstructor;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

@Service
@RequiredArgsConstructor
public class AuditService {
    private final AuditRepository repo;
    private final ObjectMapper mapper;

    public record Stats(long total, long ungrounded, double groundedRate) {}

    /** @return true if the event was saved, false if it was a duplicate (at-least-once delivery). */
    @Transactional
    public boolean ingest(String json) throws Exception {
        JsonNode n = mapper.readTree(json);
        String eventId = n.path("event_id").asText(null);
        String ref = n.path("student_ref").asText(null);
        if (eventId == null || ref == null) throw new IllegalArgumentException("invalid event: " + json);
        if (repo.existsByEventId(eventId)) return false;

        AuditEvent e = new AuditEvent();
        e.setEventId(eventId);
        e.setStudentRef(ref);
        e.setKind(n.path("kind").asText(""));
        e.setGrounded(n.path("grounded").asBoolean(false));
        e.setOccurredAt(n.hasNonNull("ts") ? OffsetDateTime.parse(n.get("ts").asText()).toInstant() : Instant.now());
        e.setReceivedAt(Instant.now());
        repo.save(e);
        return true;
    }

    public Stats stats() {
        long total = repo.count(), bad = repo.countByGrounded(false);
        return new Stats(total, bad, total == 0 ? 1.0 : (double) (total - bad) / total);
    }
}
