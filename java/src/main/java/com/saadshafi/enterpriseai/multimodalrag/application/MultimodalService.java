package com.saadshafi.enterpriseai.multimodalrag.application;

import com.saadshafi.enterpriseai.multimodalrag.domain.model.Prediction;
import com.saadshafi.enterpriseai.multimodalrag.domain.model.MultimodalRequest;
import com.saadshafi.enterpriseai.multimodalrag.domain.model.MultimodalResult;
import com.saadshafi.enterpriseai.multimodalrag.domain.policy.RiskPolicy;
import com.saadshafi.enterpriseai.multimodalrag.domain.port.in.AnalyzeMultimodalUseCase;
import com.saadshafi.enterpriseai.multimodalrag.domain.port.out.AuditPort;
import com.saadshafi.enterpriseai.multimodalrag.domain.port.out.ModelInferencePort;
import java.util.Objects;

/**
 * Application service (use case). Framework-free: it only knows ports, which keeps it
 * testable without Spring and lets adapters be swapped (Adapter + Strategy patterns).
 */
public final class MultimodalService implements AnalyzeMultimodalUseCase {

    private final ModelInferencePort inference;
    private final AuditPort audit;
    private final RiskPolicy policy;

    public MultimodalService(ModelInferencePort inference, AuditPort audit, RiskPolicy policy) {
        this.inference = Objects.requireNonNull(inference);
        this.audit = Objects.requireNonNull(audit);
        this.policy = Objects.requireNonNull(policy);
    }

    @Override
    public MultimodalResult analyze(MultimodalRequest request) {
        Prediction prediction = inference.predict(request);
        MultimodalResult result = new MultimodalResult(
                request.subjectId(),
                prediction.score(),
                policy.classify(prediction.score()),
                prediction.reasons(),
                prediction.modelVersion());
        audit.record(request, result);
        return result;
    }
}
