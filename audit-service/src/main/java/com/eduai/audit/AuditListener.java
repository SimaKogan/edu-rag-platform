package com.eduai.audit;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

@Slf4j
@Component
@RequiredArgsConstructor
public class AuditListener {
    private final AuditService service;

    @KafkaListener(topics = "${audit.topic}", groupId = "audit-service")
    public void onEvent(String payload) throws Exception {
        if (service.ingest(payload)) log.info("audit saved: {}", payload);
        else log.info("duplicate skipped");
    }
}
