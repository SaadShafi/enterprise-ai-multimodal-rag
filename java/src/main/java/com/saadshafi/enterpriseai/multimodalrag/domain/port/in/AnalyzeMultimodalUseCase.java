package com.saadshafi.enterpriseai.multimodalrag.domain.port.in;

import com.saadshafi.enterpriseai.multimodalrag.domain.model.MultimodalRequest;
import com.saadshafi.enterpriseai.multimodalrag.domain.model.MultimodalResult;

/** Inbound port (driving side): what the outside world can ask this service to do. */
public interface AnalyzeMultimodalUseCase {

    MultimodalResult analyze(MultimodalRequest request);
}
