package com.eduai.audit;

import static org.junit.jupiter.api.Assertions.*;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.*;

import com.fasterxml.jackson.databind.ObjectMapper;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.mockito.Mock;
import org.mockito.junit.jupiter.MockitoExtension;

@ExtendWith(MockitoExtension.class)
class AuditServiceTest {
    static final String OK = """
        {"event_id":"e1","ts":"2026-11-29T10:00:00+00:00","student_ref":"stu_abc","kind":"iep","grounded":true}""";
    @Mock AuditRepository repo;
    AuditService service;

    @BeforeEach void init() { service = new AuditService(repo, new ObjectMapper()); }

    @Test void savesNewEvent() throws Exception {
        when(repo.existsByEventId("e1")).thenReturn(false);
        assertTrue(service.ingest(OK));
        verify(repo).save(any(AuditEvent.class));
    }

    @Test void skipsDuplicate() throws Exception {
        when(repo.existsByEventId("e1")).thenReturn(true);
        assertFalse(service.ingest(OK));
        verify(repo, never()).save(any());
    }

    @Test void rejectsInvalidEvent() {
        assertThrows(IllegalArgumentException.class, () -> service.ingest("{\"kind\":\"iep\"}"));
    }
}
