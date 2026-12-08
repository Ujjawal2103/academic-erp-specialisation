package com.esd.academicerp.exception;

/** -> HTTP 409 (a business rule forbids the operation, e.g. deleting a specialisation that still has courses) */
public class BusinessRuleException extends RuntimeException {
    public BusinessRuleException(String message) {
        super(message);
    }
}
