package com.saadshafi.enterpriseai.multimodalrag.domain.port.out;

import com.saadshafi.enterpriseai.multimodalrag.domain.model.MultimodalRequest;
import com.saadshafi.enterpriseai.multimodalrag.domain.model.MultimodalResult;

/** Outbound port for the audit trail (log, database or event store). */
@FunctionalInterface
public interface AuditPort {

    void record(MultimodalRequest request, MultimodalResult result);
}
