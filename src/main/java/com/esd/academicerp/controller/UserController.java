package com.esd.academicerp.controller;

import com.esd.academicerp.dto.UserInfo;
import org.springframework.security.core.Authentication;
import org.springframework.security.oauth2.core.oidc.user.OidcUser;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

/** Tells the front-end who is logged in and with which role. */
@RestController
public class UserController {

    @GetMapping("/api/me")
    public UserInfo me(Authentication authentication) {
        boolean admin = authentication.getAuthorities().stream()
                .anyMatch(a -> "ROLE_ADMIN".equals(a.getAuthority()));
        String role = admin ? "ADMIN" : "USER";

        if (authentication.getPrincipal() instanceof OidcUser user) {
            return new UserInfo(user.getFullName(), user.getEmail(), role, user.getPicture());
        }
        return new UserInfo(authentication.getName(), authentication.getName(), role, null);
    }
}
