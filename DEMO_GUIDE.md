# Demo guide (viva) - Use case 2.1 Course Specialisation CRUD

The rubric asks for 4 things: (a) normal flow, (b) exception flow, (c) Google login with Admin and Normal User, (d) knowledge of where to change things.

## Before the viva (10 minutes before)
1. MySQL running; reset data: run `drop_`, `create_`, `alter_`, `insert_` scripts.
2. `mvn spring-boot:run` - wait for "Started AcademicErpApplication".
3. Open two browser profiles (or one normal + one incognito window): one will log in as admin account, the other as the normal-user account. Log out of Google in the incognito one so the account chooser appears.
4. Keep open: MySQL Workbench / terminal with `SELECT * FROM specialisation;`, the IDE with the project, `Project_Report.pdf`.

## Part 1 - Google login and roles (2 min)
1. Open http://localhost:8080 -> login page -> **Sign in with Google** with the **admin** account.
   * Header shows email and **ADMIN** badge; New / Edit / Delete buttons visible.
2. In the other window sign in with the **normal user** account.
   * **USER** badge, blue note "you can browse...", no New/Edit/Delete.
3. Say: "Role is mapped from the Google email in `RoleMappingOidcUserService` using `app.security.admin-emails`; URL rules are in `SecurityConfig`."

## Part 2 - Normal flow as admin (4 min)
1. List shows Theory & Systems, Data Science, Software Engineering with course counts.
2. Search "data" -> filters; clear it.
3. **Create**: New specialisation -> code `AI`, name `Artificial Intelligence`, description anything, year `2`, credits `20` -> Save. Toast + row appears with 0 courses.
4. **Read**: click **View courses** on Data Science -> shows CS601-CS604, "credits offered" total vs required.
5. Open AI -> choose a course in the drop-down -> **Add course** -> appears; open the drop-down again, that course is gone. Add one more.
6. **Update**: Edit AI -> change name to `AI & ML`, credits 24 -> Save. Updated everywhere.
7. **Delete**: remove the courses from AI (Remove button), then Delete AI -> confirm -> gone.
8. Show DB: `SELECT * FROM specialisation; SELECT * FROM specialisation_course;`

## Part 3 - Exception flow (4 min)
| # | Do this | You see |
|---|---|---|
| 1 | New -> Save with everything empty | Red messages under each field (client validation) |
| 2 | year 9, credits 0, code `a b!` -> Save | Same, field-level errors |
| 3 | In DevTools console / Postman send bad data to bypass JS (see below) | Server returns 400 with `fieldErrors` - proves server-side validation |
| 4 | New with code `ts` (existing TS) | 409 "A specialisation with code 'TS' already exists" |
| 5 | Delete Theory & Systems | 409 "Cannot delete ... 5 course(s) are still registered" (business rule) |
| 6 | Window B (normal user) - buttons hidden. In its DevTools console run the DELETE call below | 403 JSON "You do not have permission" |
| 7 | Private window, open http://localhost:8080/api/specialisations | 401 JSON (no stack trace, no 500) |
| 8 | http://localhost:8080/api/specialisations/9999 (as logged in user) | 404 JSON |
| 9 | Open the same specialisation in two tabs; add the same course in both | Second one gets 409 "already registered" and list refreshes |

Console snippets (run in the browser DevTools console while logged in):
```js
// server-side validation (bypassing the form) - run as ADMIN
const t = document.cookie.match(/XSRF-TOKEN=([^;]+)/)[1];
fetch('/api/specialisations',{method:'POST',headers:{'Content-Type':'application/json','X-XSRF-TOKEN':t},
  body:JSON.stringify({code:'',name:'',year:99,creditsRequired:0})}).then(r=>r.json()).then(console.log);

// 403 as a normal USER
fetch('/api/specialisations/1',{method:'DELETE',headers:{'X-XSRF-TOKEN':document.cookie.match(/XSRF-TOKEN=([^;]+)/)[1]}}).then(r=>console.log(r.status));
```

## Part 4 - "Where do I change X?" (answer these confidently)
| Question | Answer |
|---|---|
| Add a new field to Specialisation | SQL scripts (create + alter) -> `Specialisation` entity -> `SpecialisationRequest`/`Response` -> `SpecialisationService.apply()` -> `index.html` form + `app.js` (render/validate/fill) |
| Change year range 1-5 | `@Min/@Max` in `SpecialisationRequest`, `chk_specialisation_year` in alter script, `clientValidate()` in `app.js` |
| Allow delete even if courses exist | `SpecialisationService.delete()` - delete links first; relax the RESTRICT FK |
| Make another person admin | `app.security.admin-emails` in `local.properties` |
| Let USER edit | `SecurityConfig` rules + `isAdmin()` checks in `app.js` |
| Change error text / status | `GlobalExceptionHandler` and the exception thrown in the service |
| New endpoint | Controller -> Service -> Repository (+ SecurityConfig if role differs) |
| Change DB / port | `application.properties` / `local.properties` |

## Likely viva questions
* **Why DTOs?** Keep entities out of the API; validation annotations live on the request DTO.
* **Why a link table?** Specialisation-Course is many-to-many; the shared design uses Specialisation_Course.
* **Why `ddl-auto=none`?** SQL scripts are the source of truth (create/alter/insert as required).
* **Where is RBAC enforced?** URL level in `SecurityConfig` (GET = USER/ADMIN, others = ADMIN) and the UI hides buttons for USER; server is the real guard.
* **What is the CSRF cookie?** Session-based login means state-changing requests need the `X-XSRF-TOKEN` header; `CsrfCookieFilter` + `app.js` handle it.
* **How do you prevent 500s?** `GlobalExceptionHandler` maps each expected exception to a 4xx; only truly unexpected exceptions return a generic 500.
