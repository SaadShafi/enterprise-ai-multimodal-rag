package com.saadshafi.enterpriseai.multimodalrag.adapter.in.web;

import com.saadshafi.enterpriseai.multimodalrag.domain.upload.UploadValidator;
import java.io.IOException;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.multipart.MultipartFile;

@RestController
@RequestMapping("/api/v1/documents")
public class UploadController {

    private final UploadValidator validator = new UploadValidator(20L * 1024 * 1024);

    @PostMapping("/validate")
    public UploadValidator.Validated validate(@RequestParam("file") MultipartFile file) throws IOException {
        return validator.validate(file.getOriginalFilename(), file.getBytes());
    }

    @ExceptionHandler(IllegalArgumentException.class)
    @ResponseStatus(HttpStatus.UNPROCESSABLE_ENTITY)
    public String rejected(IllegalArgumentException ex) {
        return ex.getMessage();
    }
}
