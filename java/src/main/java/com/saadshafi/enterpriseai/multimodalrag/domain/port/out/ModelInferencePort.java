package com.saadshafi.enterpriseai.multimodalrag.domain.port.out;

import com.saadshafi.enterpriseai.multimodalrag.domain.model.Prediction;
import com.saadshafi.enterpriseai.multimodalrag.domain.model.MultimodalRequest;

/** Outbound port (driven side): any model runtime (Python service, ONNX, DJL) can implement it. */
@FunctionalInterface
public interface ModelInferencePort {

    Prediction predict(MultimodalRequest request);
}
