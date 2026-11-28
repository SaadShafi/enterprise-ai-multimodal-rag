package com.saadshafi.enterpriseai.multimodalrag.domain.upload;

import java.util.Arrays;
import java.util.Locale;
import java.util.Optional;

/**
 * Validates untrusted uploads before any parser touches them: type by magic bytes (not
 * extension), size limits and a safe file name (no path traversal or control characters).
 */
public final class UploadValidator {

    public enum FileType { PDF, PNG, JPEG }

    public record Validated(String safeName, FileType type, long size) {
    }

    private final long maxBytes;

    public UploadValidator(long maxBytes) {
        if (maxBytes <= 0) {
            throw new IllegalArgumentException("maxBytes must be positive");
        }
        this.maxBytes = maxBytes;
    }

    public Validated validate(String originalName, byte[] content) {
        if (content == null || content.length == 0) {
            throw new IllegalArgumentException("empty file");
        }
        if (content.length > maxBytes) {
            throw new IllegalArgumentException("file exceeds " + maxBytes + " bytes");
        }
        FileType type = sniff(content).orElseThrow(
                () -> new IllegalArgumentException("unsupported file type (allowed: PDF, PNG, JPEG)"));
        return new Validated(safeName(originalName, type), type, content.length);
    }

    static Optional<FileType> sniff(byte[] b) {
        if (startsWith(b, new byte[] {'%', 'P', 'D', 'F', '-'})) {
            return Optional.of(FileType.PDF);
        }
        if (startsWith(b, new byte[] {(byte) 0x89, 'P', 'N', 'G', 0x0D, 0x0A, 0x1A, 0x0A})) {
            return Optional.of(FileType.PNG);
        }
        if (startsWith(b, new byte[] {(byte) 0xFF, (byte) 0xD8, (byte) 0xFF})) {
            return Optional.of(FileType.JPEG);
        }
        return Optional.empty();
    }

    private static boolean startsWith(byte[] data, byte[] prefix) {
        return data.length >= prefix.length && Arrays.equals(Arrays.copyOf(data, prefix.length), prefix);
    }

    static String safeName(String original, FileType type) {
        String base = original == null ? "upload" : original.replace('\\', '/');
        base = base.substring(base.lastIndexOf('/') + 1);
        base = base.replaceAll("[^A-Za-z0-9._-]", "_").replaceAll("^\\.+", "");
        int dot = base.lastIndexOf('.');
        String stem = dot > 0 ? base.substring(0, dot) : base;
        if (stem.isBlank()) {
            stem = "upload";
        }
        stem = stem.length() > 100 ? stem.substring(0, 100) : stem;
        return stem + "." + type.name().toLowerCase(Locale.ROOT).replace("jpeg", "jpg");
    }
}
