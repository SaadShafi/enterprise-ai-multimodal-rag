package com.saadshafi.enterpriseai.multimodalrag.domain.model;

import java.util.List;

/** Outcome returned to callers and written to the audit trail. */
public record MultimodalResult(
        String subjectId,
        double score,
        RiskLevel riskLevel,
        List<String> reasons,
        String modelVersion) {

    public MultimodalResult {
        reasons = reasons == null ? List.of() : List.copyOf(reasons);
    }
}
