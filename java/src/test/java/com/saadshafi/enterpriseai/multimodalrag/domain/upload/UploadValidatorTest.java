package com.saadshafi.enterpriseai.multimodalrag.domain.upload;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.nio.charset.StandardCharsets;
import org.junit.jupiter.api.Test;

class UploadValidatorTest {

    private final UploadValidator validator = new UploadValidator(1_000);

    @Test
    void acceptsPdfByMagicBytesAndSanitisesName() {
        var v = validator.validate("../../etc/passwd report.exe", "%PDF-1.7 ...".getBytes(StandardCharsets.US_ASCII));
        assertThat(v.type()).isEqualTo(UploadValidator.FileType.PDF);
        assertThat(v.safeName()).isEqualTo("passwd_report.pdf");
    }

    @Test
    void rejectsSpoofedExtensionsAndOversizedFiles() {
        assertThatThrownBy(() -> validator.validate("invoice.pdf", "MZ executable".getBytes(StandardCharsets.US_ASCII)))
                .hasMessageContaining("unsupported");
        assertThatThrownBy(() -> validator.validate("big.pdf", new byte[2_000])).hasMessageContaining("exceeds");
        assertThatThrownBy(() -> validator.validate("e.pdf", new byte[0])).hasMessageContaining("empty");
    }

    @Test
    void detectsImages() {
        byte[] png = {(byte) 0x89, 'P', 'N', 'G', 0x0D, 0x0A, 0x1A, 0x0A, 0};
        byte[] jpg = {(byte) 0xFF, (byte) 0xD8, (byte) 0xFF, 0};
        assertThat(validator.validate("a.png", png).type()).isEqualTo(UploadValidator.FileType.PNG);
        assertThat(validator.validate(".hidden", jpg).safeName()).isEqualTo("hidden.jpg");
    }
}
