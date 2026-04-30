package com.haribo.bandibe.job.queue;

import com.haribo.bandibe.job.config.JobQueueProperties;
import lombok.RequiredArgsConstructor;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.stereotype.Component;

@RequiredArgsConstructor
@Component
public class JobQueueProducer {

    private final StringRedisTemplate stringRedisTemplate;
    private final JobQueueProperties jobQueueProperties;

    public void enqueue(Long jobId) {
        stringRedisTemplate.opsForList().rightPush(jobQueueProperties.getRedisKey(), String.valueOf(jobId));
    }
}
