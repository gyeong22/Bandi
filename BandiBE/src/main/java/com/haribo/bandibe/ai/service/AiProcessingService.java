package com.haribo.bandibe.ai.service;

import com.haribo.bandibe.ai.config.AiClientProperties;
import com.haribo.bandibe.ai.dto.AiProcessRequest;
import com.haribo.bandibe.ai.exception.AiProcessingException;
import java.util.Locale;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;
import org.springframework.stereotype.Service;
import org.springframework.util.StringUtils;
import org.springframework.web.client.RestClient;
import org.springframework.web.client.RestClientException;

@RequiredArgsConstructor
@Service
public class AiProcessingService {

    private static final String MP3_EXTENSION = ".mp3";

    private final RestClient.Builder restClientBuilder;
    private final AiClientProperties aiClientProperties;

    public byte[] process(AiProcessRequest request) {
        validateRequest(request);
        validateAiClientConfigured();

        //TODO: 이 부분은 AI가 좀 더 진행된 이후로 수정할 것 (restClient 사용할지 다른 거 사용할지)
        try {
            return restClientBuilder.clone()
                    .baseUrl(aiClientProperties.getBaseUrl().trim())
                    .build()
                    .post()
                    .uri(normalizeProcessPath())
                    .headers(headers -> applyAuthHeader(headers, aiClientProperties.getApiKey()))
                    .body(request)
                    .retrieve()
                    .body(byte[].class);
        } catch (RestClientException exception) {
            throw new AiProcessingException(
                    HttpStatus.BAD_GATEWAY,
                    "AI_PROCESSING_FAILED",
                    "AI processing request failed."
            );
        }
    }

    private void validateRequest(AiProcessRequest request) {
        if (request == null) {
            throw new AiProcessingException(HttpStatus.BAD_REQUEST, "AI_REQUEST_REQUIRED", "AI process request is required.");
        }

        validateS3Object(request.bucket(), request.key());
    }

    private void validateS3Object(String bucket, String key) {
        if (!StringUtils.hasText(bucket)) {
            throw new AiProcessingException(HttpStatus.BAD_REQUEST, "AI_SOURCE_BUCKET_REQUIRED", "bucket is required.");
        }
        if (!StringUtils.hasText(key)) {
            throw new AiProcessingException(HttpStatus.BAD_REQUEST, "AI_SOURCE_KEY_REQUIRED", "key is required.");
        }
        if (!hasMp3Extension(key)) {
            throw new AiProcessingException(HttpStatus.BAD_REQUEST, "AI_SOURCE_NOT_MP3", "Only mp3 inputs are supported.");
        }
    }

    private boolean hasMp3Extension(String value) {
        return StringUtils.hasText(value) && value.trim().toLowerCase(Locale.ROOT).endsWith(MP3_EXTENSION);
    }

    private void validateAiClientConfigured() {
        if (!StringUtils.hasText(aiClientProperties.getBaseUrl())) {
            throw new AiProcessingException(HttpStatus.SERVICE_UNAVAILABLE, "AI_CLIENT_NOT_CONFIGURED", "AI base URL is not configured.");
        }
    }

    private String normalizeProcessPath() {
        String processPath = aiClientProperties.getProcessPath();
        if (!StringUtils.hasText(processPath)) {
            return "/process";
        }
        String trimmedPath = processPath.trim();
        return trimmedPath.startsWith("/") ? trimmedPath : "/" + trimmedPath;
    }

    private void applyAuthHeader(HttpHeaders headers, String apiKey) {
        if (StringUtils.hasText(apiKey)) {
            headers.setBearerAuth(apiKey.trim());
        }
    }
}
