package com.eduai.audit;

import java.util.List;
import lombok.RequiredArgsConstructor;
import org.springframework.data.domain.PageRequest;
import org.springframework.web.bind.annotation.*;

@RestController
@RequestMapping("/api/audit")
@RequiredArgsConstructor
public class AuditController {
    private final AuditRepository repo;
    private final AuditService service;

    @GetMapping
    public List<AuditEvent> list(@RequestParam(required = false) String studentRef,
                                 @RequestParam(defaultValue = "50") int limit) {
        var page = PageRequest.of(0, Math.max(1, Math.min(limit, 200)));
        return studentRef == null ? repo.findAllByOrderByReceivedAtDesc(page)
                                  : repo.findByStudentRefOrderByReceivedAtDesc(studentRef, page);
    }

    /** Метрика качества AI в проде: доля ответов, подкреплённых источниками. */
    @GetMapping("/stats")
    public AuditService.Stats stats() { return service.stats(); }
}
