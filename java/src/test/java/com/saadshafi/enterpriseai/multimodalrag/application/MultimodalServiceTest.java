package com.saadshafi.enterpriseai.multimodalrag.application;

import static org.assertj.core.api.Assertions.assertThat;

import com.saadshafi.enterpriseai.multimodalrag.domain.model.Prediction;
import com.saadshafi.enterpriseai.multimodalrag.domain.model.RiskLevel;
import com.saadshafi.enterpriseai.multimodalrag.domain.model.MultimodalRequest;
import com.saadshafi.enterpriseai.multimodalrag.domain.model.MultimodalResult;
import com.saadshafi.enterpriseai.multimodalrag.domain.policy.RiskPolicy;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class MultimodalServiceTest {

    private final List<MultimodalResult> audited = new ArrayList<>();

    private MultimodalService serviceReturning(double score) {
        return new MultimodalService(
                request -> new Prediction(score, List.of("feature_a"), "test-1"),
                (request, result) -> audited.add(result),
                new RiskPolicy(0.5, 0.8));
    }

    @Test
    void classifiesHighScoresAsHighRiskAndAuditsTheDecision() {
        MultimodalResult result = serviceReturning(0.93).analyze(new MultimodalRequest("abc-123", Map.of("amount", 950.0)));

        assertThat(result.riskLevel()).isEqualTo(RiskLevel.HIGH);
        assertThat(result.modelVersion()).isEqualTo("test-1");
        assertThat(audited).containsExactly(result);
    }

    @Test
    void classifiesLowScoresAsLowRisk() {
        MultimodalResult result = serviceReturning(0.1).analyze(new MultimodalRequest("abc-123", Map.of()));

        assertThat(result.riskLevel()).isEqualTo(RiskLevel.LOW);
    }
}
