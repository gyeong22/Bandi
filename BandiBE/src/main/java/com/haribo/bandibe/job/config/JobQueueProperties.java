package com.haribo.bandibe.job.config;

import lombok.Getter;
import lombok.Setter;
import org.springframework.boot.context.properties.ConfigurationProperties;

@Getter
@Setter
@ConfigurationProperties(prefix = "app.job.queue")
public class JobQueueProperties {

    private String redisKey = "bandi:music-jobs";
}
