"""
Generates Project_Report.pdf
Usage:  pip install reportlab   then   python generate_report.py
Edit the three constants below (name, roll number, GitHub URL) and re-run before final submission.
"""
import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import cm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, PageBreak, Table, TableStyle,
                                Image, Preformatted, KeepTogether)

STUDENT_NAME = "YOUR NAME"
ROLL_NUMBER = "YOUR ROLL NUMBER"
GITHUB_URL = "https://github.com/<your-username>/academic-erp-specialisation"

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, "Project_Report.pdf")

ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", parent=ss["Heading1"], fontSize=17, spaceBefore=10, spaceAfter=8, textColor=colors.HexColor("#1f3b8a"))
H2 = ParagraphStyle("H2", parent=ss["Heading2"], fontSize=13, spaceBefore=10, spaceAfter=5, textColor=colors.HexColor("#2f5fd0"))
BODY = ParagraphStyle("B", parent=ss["BodyText"], fontSize=10, leading=14, spaceAfter=5)
CELL = ParagraphStyle("C", parent=BODY, fontSize=8.5, leading=11, spaceAfter=0)
CELLB = ParagraphStyle("CB", parent=CELL, fontName="Helvetica-Bold", textColor=colors.white)
CAP = ParagraphStyle("Cap", parent=BODY, fontSize=9, alignment=1, textColor=colors.grey)
CODE = ParagraphStyle("Code", fontName="Courier", fontSize=7, leading=8.6)


def P(t, s=BODY):
    return Paragraph(t, s)


def table(rows, widths, header=True):
    data = []
    for i, r in enumerate(rows):
        data.append([Paragraph(str(c), CELLB if (header and i == 0) else CELL) for c in r])
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0)
    style = [("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#b8c0d4")),
             ("VALIGN", (0, 0), (-1, -1), "TOP"),
             ("LEFTPADDING", (0, 0), (-1, -1), 4), ("RIGHTPADDING", (0, 0), (-1, -1), 4)]
    if header:
        style.append(("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#2f5fd0")))
        for i in range(1, len(rows)):
            if i % 2 == 0:
                style.append(("BACKGROUND", (0, i), (-1, i), colors.HexColor("#f3f6fd")))
    t.setStyle(TableStyle(style))
    return t


def fig(name, width_cm, caption):
    path = os.path.join(HERE, name)
    from reportlab.lib.utils import ImageReader
    w, h = ImageReader(path).getSize()
    width = width_cm * cm
    return KeepTogether([Image(path, width=width, height=width * h / w), P(caption, CAP), Spacer(1, 6)])


def sql(name):
    import textwrap
    with open(os.path.join(ROOT, "db", name), encoding="utf-8") as f:
        lines = []
        for line in f.read().splitlines():
            if len(line) > 108:
                lines += textwrap.wrap(line, 108, subsequent_indent="      ", break_long_words=False)
            else:
                lines.append(line)
    return Preformatted("\n".join(lines), CODE)


def footer(canvas, doc):
    canvas.saveState()
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(colors.grey)
    canvas.drawString(2 * cm, 1.2 * cm, "Academic ERP - Use case 2.1 Course Specialisation CRUD")
    canvas.drawRightString(A4[0] - 2 * cm, 1.2 * cm, "Page %d" % doc.page)
    canvas.restoreState()


W = A4[0] - 4 * cm
s = []

# ------------------------------------------------------------------ title page
s += [Spacer(1, 4 * cm),
      P("CSE513B - Enterprise Software Development", ParagraphStyle("t0", parent=H2, alignment=1, fontSize=14)),
      P("Mini Project Report", ParagraphStyle("t1", parent=H1, alignment=1, fontSize=26)),
      Spacer(1, 10),
      P("Academic ERP", ParagraphStyle("t2", parent=H1, alignment=1, fontSize=20, textColor=colors.black)),
      P("Use Case 2.1 - Course Specialisation CRUD", ParagraphStyle("t3", parent=H2, alignment=1, fontSize=15)),
      Spacer(1, 2 * cm),
      table([["Student name", STUDENT_NAME], ["Roll number", ROLL_NUMBER], ["Allotted use case", "2.1 Course Specialisation CRUD"],
             ["GitHub repository", GITHUB_URL],
             ["Technology", "Spring Boot 3, Spring Data JPA (Hibernate), MySQL 8, Spring Security (Google OAuth 2.0), HTML/CSS/JavaScript"]],
            [4.5 * cm, W - 4.5 * cm], header=False),
      PageBreak()]

# ------------------------------------------------------------------ 1 intro
s += [P("1. Problem statement and scope", H1),
      P("The Academic ERP is split into slices; this report covers only my slice, <b>use case 2.1 - Course Specialisation CRUD</b>: "
        "<i>Allow the employee of the admin department to create, read, update and delete course specialisations "
        "(Theory &amp; Systems, Data Science etc). On selecting a specialisation display all the courses registered under it.</i>"),
      P("<b>Implemented in this slice</b>"),
      table([["Feature", "Description"],
             ["Specialisation CRUD", "Admin can create, view, search, edit and delete specialisations (code, name, description, year, credits required)."],
             ["View courses of a specialisation", "Selecting a specialisation shows every course registered under it, with total credits offered vs credits required."],
             ["Manage courses under a specialisation", "Admin can add an existing course to a specialisation or remove it (this is the Specialisation_Course table of the shared design)."],
             ["Google OAuth + RBAC", "Login only through Google. Two roles: ADMIN (full CRUD) and USER (read-only). Separate Google accounts are used for each role."],
             ["Validation and exception handling", "Client and server validation; every expected error produces a clear JSON message with the correct 4xx status, never a 500."]],
            [4.5 * cm, W - 4.5 * cm]),
      Spacer(1, 6),
      P("<b>Out of scope (other students' slices):</b> course creation/update/delete (2.2, 2.3), students and their specialisation "
        "(5.2), and placement filters that reference specialisation. Their tables are not created here. The <i>courses</i> table is created "
        "only with the columns of the shared class diagram and is used read-only, with seed data for demonstration.")]

# ------------------------------------------------------------------ 2 architecture
s += [P("2. Technology stack and architecture", H1),
      P("The application follows the layered design: <b>Controller -> Service -> Repository -> Database</b>, with DTOs between the web "
        "layer and the entities, a global exception handler and a security layer in front of everything."),
      fig("architecture.png", 9, "Figure 1 - Layered architecture"),
      table([["Layer", "Classes", "Responsibility"],
             ["Front-end", "static/index.html, js/app.js, css/styles.css", "Single page UI, client-side validation, calls the REST API with fetch, sends the CSRF header."],
             ["Security", "SecurityConfig, RoleMappingOidcUserService, CsrfCookieFilter", "Google login, role mapping, URL-level RBAC, CSRF, JSON 401/403."],
             ["Controller", "SpecialisationController, UserController", "HTTP mapping and @Valid request validation only. No business logic."],
             ["Service", "SpecialisationService", "Business rules (unique code, delete rule, duplicate links), transactions."],
             ["Repository", "SpecialisationRepository, CourseRepository, SpecialisationCourseRepository", "Spring Data JPA queries."],
             ["Entity / DTO", "Specialisation, Course, SpecialisationCourse / *Request, *Response, ApiError", "OR mapping; DTOs keep entities out of the API."],
             ["Exception", "GlobalExceptionHandler + custom exceptions", "Maps exceptions to HTTP status + JSON message."]],
            [2.6 * cm, 6.2 * cm, W - 8.8 * cm])]

# ------------------------------------------------------------------ 3 database design
s += [P("3. Deliverable 2 - Database design", H1),
      P("3.1 Conceptual design (class diagram)", H2),
      P("Only the classes relevant to this use case are shown. <b>Specialisation</b> and <b>Course</b> have a many-to-many relationship "
        "(a course may count towards several specialisations, a specialisation groups many courses). It is modelled with the association "
        "class <b>SpecialisationCourse</b>, exactly as in the shared Academic-ERP design (Specialisation_Course)."),
      fig("class_diagram.png", 14.5, "Figure 2 - Conceptual design: class diagram"),
      table([["Class", "Attributes (as per shared design)", "Notes"],
             ["Specialisation", "id, code (unique, not null), name, description, year, creditsRequired", "Owned by this use case (full CRUD)."],
             ["Course", "id, courseCode (unique), name, description, year, term, faculty, credits, capacity", "Owned by use cases 2.2/2.3. Read-only here."],
             ["SpecialisationCourse", "id, specialisation, course", "Association class resolving the many-to-many."]],
            [3.4 * cm, 8.6 * cm, W - 12 * cm]),
      P("3.2 Logical design (OR mapping)", H2),
      P("Mapping rules applied: (1) every concrete class becomes a table; (2) an attribute becomes a column, the identifier becomes the "
        "primary key; (3) a many-to-many association becomes its own table holding two foreign keys; (4) the unique attribute "
        "becomes a unique key; (5) camelCase attribute names are mapped to snake_case columns."),
      fig("logical.png", 15.5, "Figure 3 - Logical design: relational schema (PK primary key, FK foreign key, UK unique key, NN not null, AI auto increment)"),
      table([["Class.attribute", "Table.column", "JPA mapping"],
             ["Specialisation.id", "specialisation.specialisation_id", "@Id @GeneratedValue(IDENTITY) @Column(name=...)"],
             ["Specialisation.code", "specialisation.code", "@Column(nullable=false, unique=true, length=20)"],
             ["Specialisation.creditsRequired", "specialisation.credits_required", "@Column(name=\"credits_required\")"],
             ["Course.courseCode", "courses.course_code", "@Column(name=\"course_code\", unique=true)"],
             ["SpecialisationCourse.specialisation", "specialisation_course.specialisation_id", "@ManyToOne(LAZY) @JoinColumn"],
             ["SpecialisationCourse.course", "specialisation_course.course_id", "@ManyToOne(LAZY) @JoinColumn"]],
            [5.2 * cm, 5.6 * cm, W - 10.8 * cm]),
      Spacer(1, 6),
      P("Integrity rules enforced in the database (not only in Java):"),
      table([["Constraint", "Purpose"],
             ["uk_specialisation_code", "Specialisation code is unique."],
             ["uk_courses_course_code", "Course code is unique."],
             ["uk_spec_course (specialisation_id, course_id)", "A course can be registered under a specialisation only once."],
             ["fk_spec_course_specialisation / fk_spec_course_course ... ON DELETE RESTRICT", "Cannot delete a specialisation or a course that is still linked; no orphan rows."],
             ["chk_specialisation_year (1-5), chk_specialisation_cred (1-200)", "Valid ranges even if the API is bypassed."],
             ["chk_courses_credits, chk_courses_capacity (> 0)", "Positive credits and capacity."]],
            [8 * cm, W - 8 * cm]),
      P("3.3 Implementation design (database scripts)", H2),
      P("Scripts live in the <font name='Courier'>db/</font> folder and must be run in this order (full text is in Appendix A):"),
      table([["Order", "Script", "Content"],
             ["1", "create_specialisation.sql", "CREATE DATABASE, CREATE TABLE courses / specialisation / specialisation_course (columns and primary keys only)."],
             ["2", "alter_specialisation.sql", "ALTER TABLE: unique keys, CHECK constraints, foreign keys, index."],
             ["3", "insert_specialisation.sql", "Seed data: 12 courses, 3 specialisations, course-to-specialisation links."],
             ["-", "drop_specialisation.sql", "Utility to reset the database before a fresh demo."]],
            [1.4 * cm, 5.2 * cm, W - 6.6 * cm]),
      Spacer(1, 6),
      P("Best practices followed: separate DDL, constraint and data scripts; scripts are re-runnable where possible (IF NOT EXISTS); "
        "named constraints; surrogate auto-increment primary keys; Hibernate runs with <font name='Courier'>ddl-auto=none</font> so the "
        "SQL scripts are the single source of truth for the schema.")]

# ------------------------------------------------------------------ 4 implementation
s += [P("4. Implementation details", H1),
      P("4.1 REST API", H2),
      table([["Method", "URL", "Role", "Purpose", "Success"],
             ["GET", "/api/me", "ADMIN, USER", "Current user, email and role", "200"],
             ["GET", "/api/specialisations?q=", "ADMIN, USER", "List / search by code or name", "200"],
             ["GET", "/api/specialisations/{id}", "ADMIN, USER", "One specialisation", "200"],
             ["POST", "/api/specialisations", "ADMIN", "Create", "201"],
             ["PUT", "/api/specialisations/{id}", "ADMIN", "Update", "200"],
             ["DELETE", "/api/specialisations/{id}", "ADMIN", "Delete (only if no courses linked)", "204"],
             ["GET", "/api/specialisations/{id}/courses", "ADMIN, USER", "Courses registered under it", "200"],
             ["GET", "/api/specialisations/{id}/available-courses", "ADMIN, USER", "Courses that can still be added", "200"],
             ["POST", "/api/specialisations/{id}/courses", "ADMIN", "Add a course {courseId}", "201"],
             ["DELETE", "/api/specialisations/{id}/courses/{courseId}", "ADMIN", "Remove a course", "204"]],
            [1.6 * cm, 6.2 * cm, 2.4 * cm, W - 12.6 * cm, 1.4 * cm]),
      P("4.2 Validation rules", H2),
      table([["Field", "Rule", "Where enforced"],
             ["code", "required, 2-20 chars, letters/digits/-/_ ; stored upper-case; unique (case-insensitive)", "JS, @Pattern, service check, DB unique key"],
             ["name", "required (not blank), max 100 chars", "JS, @NotBlank/@Size, DB NOT NULL"],
             ["description", "optional, max 1000 chars", "JS, @Size"],
             ["year", "required integer 1-5", "JS, @Min/@Max, DB CHECK"],
             ["creditsRequired", "required integer 1-200 (default 20 as in use case 5.2)", "JS, @Min/@Max, DB CHECK"],
             ["courseId (link)", "required; must exist; must not already be linked", "@NotNull, service, DB unique key"]],
            [3 * cm, 8.4 * cm, W - 11.4 * cm]),
      P("4.3 Exception handling", H2),
      P("All errors go through <font name='Courier'>GlobalExceptionHandler</font> and return the same JSON shape "
        "(timestamp, status, error, message, optional fieldErrors). Stack traces are never sent to the client."),
      table([["Situation", "Exception", "HTTP", "Message shown to user"],
             ["Empty / invalid fields", "MethodArgumentNotValidException", "400", "Per-field messages under each input"],
             ["Broken JSON / wrong types", "HttpMessageNotReadable / TypeMismatch", "400", "Malformed request body / invalid value"],
             ["Not signed in", "Security entry point", "401", "Please sign in with Google to continue"],
             ["USER tries to modify (or bad CSRF)", "Security access-denied handler", "403", "You do not have permission..."],
             ["Specialisation / course id missing", "ResourceNotFoundException", "404", "Specialisation with id X not found"],
             ["Duplicate code, course already linked", "DuplicateResourceException", "409", "A specialisation with code 'TS' already exists"],
             ["Delete specialisation that has courses", "BusinessRuleException", "409", "Cannot delete ...: N course(s) still registered"],
             ["DB constraint hit by a race", "DataIntegrityViolationException", "409", "Conflicts with existing data"],
             ["Wrong HTTP method / media type", "HttpRequestMethodNotSupported / MediaType", "405 / 415", "Generic message"],
             ["Anything unexpected", "Exception", "500", "Generic message; details only in the server log"]],
            [4.4 * cm, 5.2 * cm, 1.4 * cm, W - 11 * cm]),
      P("5. Security - Google OAuth with RBAC", H1),
      P("Spring Security's OAuth 2.0 / OpenID Connect client authenticates the user with Google. After login, "
        "<font name='Courier'>RoleMappingOidcUserService</font> looks at the verified Google email: if it is in "
        "<font name='Courier'>app.security.admin-emails</font> the user gets <b>ROLE_ADMIN</b> (employee of the admin department), "
        "any other Google account gets <b>ROLE_USER</b>. Two different Google accounts are therefore used, one per role."),
      table([["Action", "Not logged in", "USER", "ADMIN"],
             ["Open the web page / login screen", "Yes", "Yes", "Yes"],
             ["View specialisations and their courses (GET)", "401", "Yes", "Yes"],
             ["Create / edit / delete specialisation (POST/PUT/DELETE)", "401", "403 (buttons hidden)", "Yes"],
             ["Add / remove course of a specialisation", "401", "403 (buttons hidden)", "Yes"]],
            [8 * cm, 2.6 * cm, 3 * cm, W - 13.6 * cm]),
      Spacer(1, 6),
      P("Additional protections: CSRF protection with the double-submit cookie (XSRF-TOKEN cookie + X-XSRF-TOKEN header); all dynamic "
        "values are HTML-escaped in the UI to prevent XSS; secrets (Google client secret, DB password) are kept in the git-ignored "
        "<font name='Courier'>local.properties</font> and never committed."),
      P("6. Where to change the software (for the viva)", H1),
      table([["If we want to ...", "Change these places"],
             ["Add a new field to Specialisation (e.g. 'level')", "db/create + alter scripts -> Specialisation entity -> SpecialisationRequest / Response DTOs -> SpecialisationService.apply() -> index.html form + app.js (render, validate, form fill)"],
             ["Change a validation rule (e.g. year range)", "SpecialisationRequest annotations; DB CHECK in alter_specialisation.sql; clientValidate() in app.js"],
             ["Allow delete with cascade of the course links", "SpecialisationService.delete(): remove links before deleting; relax the RESTRICT foreign key in alter script"],
             ["Make a second account an admin", "app.security.admin-emails in local.properties (RoleMappingOidcUserService reads it)"],
             ["Allow USER role to edit", "SecurityConfig authorizeHttpRequests rules; show buttons in app.js isAdmin()"],
             ["Add a new endpoint", "SpecialisationController -> SpecialisationService -> repository method; SecurityConfig if the role rule differs"],
             ["Change an error message / status code", "GlobalExceptionHandler (and the exception thrown in SpecialisationService)"],
             ["Change DB / port / OAuth settings", "application.properties and local.properties"]],
            [5.5 * cm, W - 5.5 * cm])]

# ------------------------------------------------------------------ 7 tests
s += [P("7. Test cases", H1),
      table([["#", "Scenario", "Steps", "Expected result"],
             ["N1", "Login as admin", "Sign in with the admin Google account", "ADMIN badge, New/Edit/Delete buttons visible"],
             ["N2", "Create specialisation", "New specialisation -> code AI, name Artificial Intelligence, year 2, credits 20", "Success toast, appears in list with 0 courses"],
             ["N3", "View courses", "Click View courses on Data Science", "Courses CS601-CS604 with credits total"],
             ["N4", "Add course", "Open AI -> choose a course -> Add course", "Course appears, count increases, drop-down no longer lists it"],
             ["N5", "Edit", "Edit AI -> change name/credits", "Updated in list and detail"],
             ["N6", "Remove course and delete", "Remove all courses of AI, then Delete", "Specialisation removed"],
             ["N7", "Search", "Type 'data' in search box", "Only matching specialisations"],
             ["N8", "Login as normal user", "Sign in with the second Google account", "USER badge, read-only note, no modify buttons"],
             ["E1", "Empty form", "Save with empty fields", "Field messages, no request fails with 500"],
             ["E2", "Invalid values", "year 9, credits 0, code 'a b!'", "400 with field errors"],
             ["E3", "Duplicate code", "Create another with code TS (or ts)", "409 'already exists'"],
             ["E4", "Delete with courses", "Delete Theory &amp; Systems", "409 'Cannot delete ... courses still registered'"],
             ["E5", "Duplicate course link", "Add same course twice (second tab)", "409 message, lists refresh"],
             ["E6", "Non-existent id", "Open /api/specialisations/9999", "404 JSON"],
             ["E7", "Malformed JSON", "POST invalid body with curl/Postman", "400 'Malformed request body'"],
             ["E8", "USER calls modify API", "As USER: DELETE /api/specialisations/1", "403 JSON"],
             ["E9", "Not logged in", "Open /api/specialisations in private window", "401 JSON, UI shows login"],
             ["E10", "Backend down", "Stop server, click anything", "Toast 'Cannot reach the server'"]],
            [0.9 * cm, 3.4 * cm, 6.7 * cm, W - 11 * cm]),
      P("8. How to run", H1),
      P("1) Install JDK 17+, Maven and MySQL 8. 2) Run the three scripts in <font name='Courier'>db/</font> in order. "
        "3) Copy <font name='Courier'>local.properties.example</font> to <font name='Courier'>local.properties</font> and fill DB password, "
        "Google client id/secret and admin email. 4) <font name='Courier'>mvn spring-boot:run</font> and open http://localhost:8080. "
        "Detailed steps, including Google Cloud Console setup, are in README.md in the repository."),
      P("9. Screenshots", H1),
      P("Add the screenshots listed below after running the application (login page, admin list, create dialog with validation errors, "
        "specialisation detail with courses, delete-blocked message, read-only view for normal user)."),
      PageBreak()]

# ------------------------------------------------------------------ appendix
s += [P("Appendix A - Database scripts", H1)]
for f in ["create_specialisation.sql", "alter_specialisation.sql", "insert_specialisation.sql"]:
    s += [P(f, H2), sql(f), Spacer(1, 8)]

doc = SimpleDocTemplate(OUT, pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.8 * cm, bottomMargin=2 * cm,
                        title="ESD Project Report - Course Specialisation CRUD", author=STUDENT_NAME)
doc.build(s, onFirstPage=footer, onLaterPages=footer)
print("written", OUT)
