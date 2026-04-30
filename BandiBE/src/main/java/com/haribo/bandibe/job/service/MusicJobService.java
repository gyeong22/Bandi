package com.haribo.bandibe.job.service;

import com.haribo.bandibe.job.domain.JobStatus;
import com.haribo.bandibe.job.domain.MusicJob;
import com.haribo.bandibe.job.dto.JobCreateRequest;
import com.haribo.bandibe.job.dto.JobCreateResponse;
import com.haribo.bandibe.job.dto.JobResponse;
import com.haribo.bandibe.job.dto.JobStatusUpdateRequest;
import com.haribo.bandibe.job.exception.JobException;
import com.haribo.bandibe.job.queue.JobQueueProducer;
import com.haribo.bandibe.job.repository.MusicJobRepository;
import java.net.URI;
import java.net.URISyntaxException;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.transaction.support.TransactionSynchronization;
import org.springframework.transaction.support.TransactionSynchronizationManager;
import org.springframework.transaction.annotation.Transactional;

@RequiredArgsConstructor
@Service
public class MusicJobService {

    private final MusicJobRepository musicJobRepository;
    private final JobQueueProducer jobQueueProducer;

    @Transactional
    public JobCreateResponse create(JobCreateRequest request) {
        String url = normalizeUrl(request.url());
        validateHttpUrl(url, "INVALID_JOB_URL", "Only valid HTTP/HTTPS music URLs are allowed.");

        MusicJob job = musicJobRepository.save(MusicJob.pending(url));
        enqueueAfterCommit(job.getId());

        return new JobCreateResponse(job.getId());
    }

    @Transactional(readOnly = true)
    public JobResponse get(Long jobId) {
        return JobResponse.from(findJob(jobId));
    }

    @Transactional
    public JobResponse updateStatus(Long jobId, JobStatusUpdateRequest request) {
        MusicJob job = findJob(jobId);
        validateStatusPayload(request);

        job.updateStatus(
                request.status(),
                normalizeNullable(request.s3Url()),
                request.duration(),
                normalizeNullable(request.errorMessage())
        );

        return JobResponse.from(job);
    }

    private MusicJob findJob(Long jobId) {
        return musicJobRepository.findById(jobId)
                .orElseThrow(() -> new JobException(HttpStatus.NOT_FOUND, "JOB_NOT_FOUND", "Job not found."));
    }

    private void enqueueAfterCommit(Long jobId) {
        if (!TransactionSynchronizationManager.isSynchronizationActive()) {
            jobQueueProducer.enqueue(jobId);
            return;
        }

        TransactionSynchronizationManager.registerSynchronization(new TransactionSynchronization() {
            @Override
            public void afterCommit() {
                jobQueueProducer.enqueue(jobId);
            }
        });
    }

    private void validateStatusPayload(JobStatusUpdateRequest request) {
        String s3Url = normalizeNullable(request.s3Url());

        if (request.status() == JobStatus.DONE) {
            if (s3Url == null) {
                throw new JobException(HttpStatus.BAD_REQUEST, "JOB_RESULT_REQUIRED", "s3Url is required when status is DONE.");
            }
            validateHttpUrl(s3Url, "INVALID_S3_URL", "s3Url must be a valid HTTP/HTTPS URL.");
        }
    }

    private String normalizeUrl(String url) {
        return url == null ? null : url.trim();
    }

    private String normalizeNullable(String value) {
        if (value == null || value.isBlank()) {
            return null;
        }
        return value.trim();
    }

    private void validateHttpUrl(String url, String code, String message) {
        if (url == null || url.isBlank()) {
            throw new JobException(HttpStatus.BAD_REQUEST, code, message);
        }

        try {
            URI uri = new URI(url);
            String scheme = uri.getScheme();
            if (!("http".equalsIgnoreCase(scheme) || "https".equalsIgnoreCase(scheme)) || uri.getHost() == null) {
                throw new JobException(HttpStatus.BAD_REQUEST, code, message);
            }
        } catch (URISyntaxException exception) {
            throw new JobException(HttpStatus.BAD_REQUEST, code, message);
        }
    }
}
