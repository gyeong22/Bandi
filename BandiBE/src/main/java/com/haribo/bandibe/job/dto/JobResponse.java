package com.haribo.bandibe.job.dto;

import com.haribo.bandibe.job.domain.JobStatus;
import com.haribo.bandibe.job.domain.MusicJob;
import java.time.LocalDateTime;

public record JobResponse(
        Long id,
        String url,
        JobStatus status,
        String s3Url,
        Long duration,
        String errorMessage,
        LocalDateTime createdAt,
        LocalDateTime updatedAt
) {

    public static JobResponse from(MusicJob job) {
        return new JobResponse(
                job.getId(),
                job.getUrl(),
                job.getStatus(),
                job.getS3Url(),
                job.getDuration(),
                job.getErrorMessage(),
                job.getCreatedAt(),
                job.getUpdatedAt()
        );
    }
}
