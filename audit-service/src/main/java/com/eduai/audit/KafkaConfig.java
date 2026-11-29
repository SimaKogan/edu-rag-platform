package com.eduai.audit;

import com.fasterxml.jackson.core.JsonProcessingException;
import org.apache.kafka.clients.admin.NewTopic;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.kafka.config.TopicBuilder;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.kafka.listener.DeadLetterPublishingRecoverer;
import org.springframework.kafka.listener.DefaultErrorHandler;
import org.springframework.util.backoff.FixedBackOff;

@Configuration
public class KafkaConfig {
    @Bean NewTopic auditTopic(@Value("${audit.topic}") String t) {
        return TopicBuilder.name(t).partitions(3).replicas(1).build();
    }

    // The DLT needs the same partition count: the recoverer publishes to the same partition number
    @Bean NewTopic auditDlt(@Value("${audit.topic}") String t) {
        return TopicBuilder.name(t + ".DLT").partitions(3).replicas(1).build();
    }

    /** 3 retries, 1s apart, then the record goes to <topic>.DLT. Malformed events are not retried. */
    @Bean DefaultErrorHandler errorHandler(KafkaTemplate<Object, Object> template) {
        var handler = new DefaultErrorHandler(new DeadLetterPublishingRecoverer(template), new FixedBackOff(1000L, 3));
        handler.addNotRetryableExceptions(IllegalArgumentException.class, JsonProcessingException.class);
        return handler;
    }
}
