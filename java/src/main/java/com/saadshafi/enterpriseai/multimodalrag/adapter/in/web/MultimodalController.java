package com.saadshafi.enterpriseai.multimodalrag.adapter.in.web;

import com.saadshafi.enterpriseai.multimodalrag.domain.model.MultimodalRequest;
import com.saadshafi.enterpriseai.multimodalrag.domain.model.MultimodalResult;
import com.saadshafi.enterpriseai.multimodalrag.domain.port.in.AnalyzeMultimodalUseCase;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;
import java.util.List;
import java.util.Map;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

/** Driving adapter: REST API. DTOs are separate from domain types so the API can evolve safely. */
@RestController
@RequestMapping("/api/v1/questions")
public class MultimodalController {

    private final AnalyzeMultimodalUseCase useCase;

    public MultimodalController(AnalyzeMultimodalUseCase useCase) {
        this.useCase = useCase;
    }

    @PostMapping("/analyze")
    public AnalyzeResponse analyze(@Valid @RequestBody AnalyzeRequest body) {
        MultimodalResult result = useCase.analyze(new MultimodalRequest(body.subjectId(), body.features()));
        return AnalyzeResponse.from(result);
    }

    public record AnalyzeRequest(
            @NotBlank @Size(max = 128) @Pattern(regexp = "[A-Za-z0-9._-]+") String subjectId,
            @NotNull @Size(max = MultimodalRequest.MAX_FEATURES) Map<String, Double> features) {
    }

    public record AnalyzeResponse(
            String subjectId, double score, String riskLevel, List<String> reasons, String modelVersion) {

        static AnalyzeResponse from(MultimodalResult result) {
            return new AnalyzeResponse(
                    result.subjectId(),
                    result.score(),
                    result.riskLevel().name(),
                    result.reasons(),
                    result.modelVersion());
        }
    }
}
