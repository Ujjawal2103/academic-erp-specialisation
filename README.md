# Academic ERP - Use Case 2.1: Course Specialisation CRUD

ESD (CSE513B) mini project. Only my allotted slice of the Academic ERP is implemented.

**Stack:** Spring Boot 3.3 (Java 17+), Spring Data JPA / Hibernate, MySQL 8, Spring Security with Google OAuth 2.0 (OIDC), plain HTML/CSS/JavaScript front-end served by Spring Boot.

## What it does
* Admin (employee of admin department): create / view / search / edit / delete course specialisations, view all courses registered under a specialisation, add or remove courses of a specialisation.
* Normal user: read-only (browse specialisations and their courses).
* Login only through Google. Role is decided from the Google email (`app.security.admin-emails`).
* Validation on client and server; expected errors return clean JSON 4xx messages (never 500).

## Project layout
```
db/                         create_ / alter_ / insert_ / drop_ SQL scripts
src/main/java/.../config    SecurityConfig, RoleMappingOidcUserService, CsrfCookieFilter
src/main/java/.../controller REST controllers
src/main/java/.../service   business logic
src/main/java/.../repository Spring Data JPA repositories
src/main/java/.../entity    JPA entities (Specialisation, Course, SpecialisationCourse)
src/main/java/.../dto       request/response DTOs + ApiError
src/main/java/.../exception custom exceptions + GlobalExceptionHandler
src/main/resources/static   index.html, css/styles.css, js/app.js
docs/                       diagrams + generate_report.py
Project_Report.pdf          report with the database design
DEMO_GUIDE.md               how to demo to the TA
```

## 1. Prerequisites
* JDK 17 or newer (`java -version`)
* Maven 3.8+ (`mvn -v`)  - or just open the folder in IntelliJ IDEA / VS Code and let it import the Maven project
* MySQL 8.0.16+ running locally

## 2. Create the database
From the project folder:
```bash
mysql -u root -p < db/create_specialisation.sql
mysql -u root -p < db/alter_specialisation.sql
mysql -u root -p < db/insert_specialisation.sql
```
(To start again from scratch: `mysql -u root -p < db/drop_specialisation.sql` and run the three scripts again.)

## 3. Google OAuth setup (one time, ~5 minutes)
1. Go to <https://console.cloud.google.com> and create/select a project.
2. **APIs & Services -> OAuth consent screen**: choose *External*, fill app name + your email, save. Keep it in **Testing** mode and under **Test users** add BOTH Google accounts you will demo with (the admin account and the normal-user account).
3. **APIs & Services -> Credentials -> Create credentials -> OAuth client ID** -> application type **Web application**.
4. **Authorized redirect URIs**: add exactly `http://localhost:8080/login/oauth2/code/google`
5. Copy the **Client ID** and **Client secret**.

## 4. Configure
```bash
cp local.properties.example local.properties      # Windows: copy local.properties.example local.properties
```
Edit `local.properties` and set: MySQL password, Google client id + secret, and `app.security.admin-emails` = the Google email that should be ADMIN.
Any other Google account that logs in is a normal USER. (`local.properties` is git-ignored, so secrets are never committed.)

## 5. Run
```bash
mvn spring-boot:run
```
Open <http://localhost:8080> and click **Sign in with Google**.
Run it from the folder that contains `local.properties` (the project root).

## 6. Troubleshooting
| Problem | Fix |
|---|---|
| `redirect_uri_mismatch` from Google | Redirect URI in Cloud Console must be exactly `http://localhost:8080/login/oauth2/code/google` |
| `Access blocked: app has not completed verification` | Add the Google account under *OAuth consent screen -> Test users* |
| Everyone logs in as USER | Your admin email is missing/misspelled in `app.security.admin-emails`; restart the app after changing it |
| `Access denied for user 'root'` / communications link failure | Wrong MySQL password in `local.properties`, or MySQL not running |
| `Table ... doesn't exist` | Run the three SQL scripts in order |
| Port 8080 busy | Set `server.port=8081` in `local.properties` AND update the redirect URI in Google Console |

## 7. API summary
| Method | URL | Role |
|---|---|---|
| GET | /api/me | any logged-in |
| GET | /api/specialisations?q= | ADMIN, USER |
| GET | /api/specialisations/{id} | ADMIN, USER |
| POST | /api/specialisations | ADMIN |
| PUT | /api/specialisations/{id} | ADMIN |
| DELETE | /api/specialisations/{id} | ADMIN (409 if it still has courses) |
| GET | /api/specialisations/{id}/courses | ADMIN, USER |
| GET | /api/specialisations/{id}/available-courses | ADMIN, USER |
| POST | /api/specialisations/{id}/courses  `{ "courseId": 1 }` | ADMIN |
| DELETE | /api/specialisations/{id}/courses/{courseId} | ADMIN |

## 8. Regenerating the report
Edit name / roll number / GitHub URL at the top of `docs/generate_report.py`, then:
```bash
pip install reportlab
python docs/generate_report.py
```
