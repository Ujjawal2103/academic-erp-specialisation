package com.esd.academicerp.exception;

/** -> HTTP 409 (unique constraint would be violated) */
public class DuplicateResourceException extends RuntimeException {
    public DuplicateResourceException(String message) {
        super(message);
    }
}
