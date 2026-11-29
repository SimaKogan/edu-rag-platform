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

    // DLT должен иметь столько же партиций, т.к. recoverer пишет в ту же партицию
    @Bean NewTopic auditDlt(@Value("${audit.topic}") String t) {
        return TopicBuilder.name(t + ".DLT").partitions(3).replicas(1).build();
    }

    /** 3 повтора с паузой 1с, затем сообщение уходит в <topic>.DLT. Битые события не ретраим. */
    @Bean DefaultErrorHandler errorHandler(KafkaTemplate<Object, Object> template) {
        var handler = new DefaultErrorHandler(new DeadLetterPublishingRecoverer(template), new FixedBackOff(1000L, 3));
        handler.addNotRetryableExceptions(IllegalArgumentException.class, JsonProcessingException.class);
        return handler;
    }
}
