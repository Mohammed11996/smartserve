# smartserve #
SmartServe
AI-Assisted Home Services Platform
Software Requirements Specification (SRS)
Student: Mohammed Asif, MCA (2025-2027), JNTUA

1. Introduction
1.1 Purpose
This document specifies the functional and non-functional requirements of SmartServe, a web-based platform
that connects customers in small and medium towns with verified local home-service technicians. It is intended
for the project guide, the developer, and the examiners as the reference for what the system must do.
1.2 Scope
SmartServe covers booking, tracking, reviews, technician verification, OTP-based job start, and administration
for 30 home services across electrical, plumbing, appliance repair, carpentry and painting, and electronics and
networking setup. Three intelligent components are included: a problem classifier, a technician matching engine,
and a price estimator.
1.3 The AI approach used (no Machine Learning)
The intelligent layer uses rule-based artificial intelligence techniques. No model is trained on data and no
scikit-learn or other ML library is used. The techniques are: keyword and synonym rules with fuzzy string
matching for problem classification; a weighted scoring function for technician ranking; and a formula-based
estimator with admin-maintained base prices for price ranges. These are transparent, explainable, and need no
training dataset, which suits a project that must be completed quickly.
1.4 Definitions
Term
Meaning
Customer
Technician
End user who describes a problem and books a service.
Verified service provider who offers skills and accepts jobs.
Admin
Platform operator who verifies technicians and manages services, prices and complaints.
Service
A bookable item, such as tap repair or fan installation, under a category.
Urgency level
OTP
Normal, Same-day or Emergency, derived from the problem text.
One-time password shown to the customer and entered by the technician to start a job.
1.5 References
Urban Company and Housejoy (market reference); Flask documentation; MySQL Reference Manual; Bootstrap
documentation; Python standard library (difflib, re).
2. Overall Description
2.1 Product perspective
SmartServe is a standalone web application with three roles sharing one login system. It is aimed at the gap that
national platforms leave open in smaller towns, where customers rely on word of mouth and technicians have no
way to build a verifiable reputation.
2.2 User classes
User class
Main goals
Customer
Register with documents, select skills, set availability, accept or decline jobs, start jobs with OTP,
and complete jobs.
Describe a problem in plain text, see the category and price range, book a slot, track status, pay or
confirm, and review the technician.
Technician
User class
Admin
Main goals
Verify technicians, manage services and base prices, assign or reassign jobs, handle complaints,
and view analytics.
2.3 Operating environment- Browser: latest Chrome, Edge, Firefox; responsive layout for mobile and desktop.- Server: Python 3.10 or later with Flask; deployed locally for demo, optionally on a free host.- Database: MySQL 8.x.- Frontend: HTML5, CSS3, Bootstrap 5, minimal JavaScript for form validation.
2.4 Constraints- Must be completed by end of January 2027 (about 7 weeks from December 13, 2026).- Single developer; no paid APIs. Maps distance uses stored pin-code or city-zone coordinates, not live GPS.- No machine learning training or external AI services.- Payments are simulated (cash or mock UPI reference) unless a sandbox gateway is available.
2.5 Assumptions and dependencies- Admin seeds the service catalogue and base prices before demo.- Technicians are verified manually by admin using uploaded ID and skill proof.- Email or SMS is simulated by writing messages to a notifications table and the screen.
3. Functional Requirements
3.1 Authentication and roles (FR-AU)
ID
Requirement
FR-AU-01
FR-AU-02
The system shall allow registration for customers and technicians with name, mobile,
email, city and password.
Priority
High
The system shall authenticate users by email or mobile and password, storing passwords
as salted hashes.
High
FR-AU-03
FR-AU-04
The system shall restrict pages by role (customer, technician, admin) and deny access
otherwise.
The system shall allow logout and password reset through a simulated OTP.
High
Medium
3.2 Customer module (FR-CU)
ID
Requirement
FR-CU-01
FR-CU-02
The customer shall browse services by category and search by name or keyword.
The customer shall describe a problem in free text and receive a suggested service,
category and urgency (see Section 4.1).
Priority
High
High
FR-CU-03
FR-CU-04
The customer shall see an estimated price range before confirming a booking (see
Section 4.3).
High
The customer shall view a ranked list of available technicians and choose one, or accept
the top-ranked one (see Section 4.2).
FR-CU-05
The customer shall book a date and time slot, and add an address and notes.
High
High
ID Requirement Priority
FR-CU-06 The customer shall track booking status: Requested, Accepted, Started, Completed,
Cancelled.
High
FR-CU-07 The customer shall cancel a booking before the technician starts the job. Medium
FR-CU-08 The customer shall view the 4-digit OTP for the booking and share it with the technician
on arrival.
High
FR-CU-09 The customer shall rate (1 to 5) and review a completed job once. High
FR-CU-10 The customer shall raise a complaint on a booking, which goes to admin. Medium
3.3 Technician module (FR-TE)
ID Requirement Priority
FR-TE-01 The technician shall upload ID proof and skill certificate; account remains Pending until
admin approval.
High
FR-TE-02 The technician shall select one or more skills from the service catalogue. High
FR-TE-03 The technician shall set weekly availability (days and time windows) and a service radius
in km.
High
FR-TE-04 The technician shall accept or decline a requested booking; declined bookings go to the
next ranked technician.
High
FR-TE-05 The technician shall start a job only by entering the customer OTP. High
FR-TE-06 The technician shall mark a job Completed and enter the final amount. High
FR-TE-07 The technician shall view own rating, completed jobs count and earnings summary. Medium
3.4 Admin module (FR-AD)
ID Requirement Priority
FR-AD-01 The admin shall approve, reject or suspend technician accounts after reviewing
documents.
High
FR-AD-02 The admin shall add, edit, deactivate services and set base price, category and default
urgency.
High
FR-AD-03 The admin shall manage discounts or promotional codes for services. Low
FR-AD-04 The admin shall view all bookings and manually assign or reassign a technician. High
FR-AD-05 The admin shall review and resolve complaints, with status Open, In Review, Resolved. High
FR-AD-06 The admin shall view a dashboard: bookings per day, revenue, top services, average
rating per technician.
Medium
FR-AD-07 The admin shall edit the keyword rules used by the problem classifier (see Section 4). Low
3.5 Notifications and reviews (FR-NR)
ID Requirement Priority
FR-NR-01 The system shall create an in-app notification for each booking status change. High
FR-NR-02 The system shall email or log a simulated message on booking acceptance and
completion.
Low
FR-NR-03 The system shall compute a technician average rating from all reviews after each new
review.
High
4. Intelligent Module (Rule-Based AI)
4.1 Problem classifier
Input: the customer's text, for example 'tap leaking under sink'. Steps: (1) lowercase the text and remove
punctuation; (2) expand synonyms from a dictionary (for example 'bulb' to 'light', 'geyser' to 'water heater'); (3)
correct common misspellings using difflib.get_close_matches against the keyword list; (4) score each category
by summing keyword weights, for example leak = 3, tap = 2, pipe = 2 for Plumbing; (5) choose the category with
the highest score; if the top score is below a threshold, return 'Other' and ask the customer to pick manually; (6)
assign urgency by checking urgency keywords: 'flood', 'burst', 'sparking', 'gas smell', 'no power' give Emergency,
'today', 'urgent' give Same-day, otherwise Normal.
Output: service category, suggested service, urgency level and a confidence label (High, Medium, Low).
4.2 Technician matching engine
For each eligible technician (verified, has the skill, is available in the requested slot, and is within radius),
compute: Score = 0.40 x Skill + 0.25 x Distance + 0.20 x Availability + 0.15 x Rating, where Skill = 1.0 for an
exact skill match and 0.5 for a related skill; Distance = max(0, 1 - km / radius); Availability = 1 if free in the slot,
otherwise excluded; Rating = average rating / 5 (default 0.6 for new technicians). Technicians are sorted by
score; ties are broken by number of completed jobs.
4.3 Price estimator
Estimated price range = Base price x Urgency multiplier x Complexity factor, with a lower bound of 0.9 times and
an upper bound of 1.15 times the result. Urgency multipliers: Normal 1.00, Same-day 1.25, Emergency 1.50.
Complexity factor = 1.00 + 0.15 for each complexity keyword present (for example 'replace', 'full', 'installation',
'multiple'), capped at 1.45. Base prices are set by the admin for each service. The estimate is displayed as a
range and labelled as an estimate.
5. Non-Functional Requirements
ID
Category
Requirement
NFR-01
NFR-02
Security
Usability
Passwords hashed; all forms protected against CSRF; SQL queries parameterised;
uploads restricted to PDF, JPG, PNG under 2 MB.
Customer can complete a booking in five steps or fewer; forms show inline validation
messages.
NFR-03
NFR-04
Performance
Reliability
Pages load within 2 seconds on a local network with 100 bookings in the database.
Customer phone numbers are shown to the assigned technician only after the booking
is accepted.
Booking and OTP data persist across restarts; status changes are atomic database
transactions.
NFR-05
NFR-06
Responsiveness
Maintainability
Layout works on screens from 360 px to 1920 px wide using Bootstrap grid.
Code split into Flask blueprints (auth, customer, technician, admin, ai) with comments
and a README.
NFR-07
NFR-08
Explainability
Privacy
Classifier and matching results show the reason, for example 'Matched: Plumbing
(leak, tap)'.
6. System Design
6.1 Architecture
Three-layer web architecture: Presentation (Jinja2 templates with Bootstrap), Application (Flask blueprints and
the rule-based AI module as a plain Python package), and Data (MySQL accessed through SQLAlchemy or
mysql-connector).
6.2 Technology stack
Layer Technology
Backend Python 3, Flask, Flask-Login, Flask-WTF (CSRF)
Database MySQL 8, SQLAlchemy ORM
Frontend HTML5, CSS3, Bootstrap 5, JavaScript (validation)
AI module Python standard library only: re, difflib, dictionaries and formulas
Tools Git and GitHub, VS Code, MySQL Workbench, Postman for testing
6.3 Main database entities
Entity Key fields
User id, name, email, mobile, password_hash, role, city, status
TechnicianProfile user_id, id_proof, status, radius_km, avg_rating, jobs_completed
Service id, name, category, base_price, default_urgency, active
TechnicianSkill technician_id, service_id, related_flag
Availability technician_id, weekday, start_time, end_time
Booking id, customer_id, technician_id, service_id, problem_text, urgency, est_min, est_max, slot,
address, status, otp
Review booking_id, rating, comment, created_at
Complaint booking_id, raised_by, text, status
Notification user_id, message, read_flag, created_at
Keyword category, term, weight, type (category, urgency, complexity, synonym)
7. Use Case Summary
Use case Actor Brief flow
UC-01 Book a service from problem
text
Customer Describe problem, review suggested category and price range,
pick technician, confirm slot, receive OTP.
UC-02 Accept and complete a job Technician Accept request, arrive, enter OTP to start, complete job, enter
amount.
UC-03 Verify a technician Admin Review documents, approve or reject, activate skills.
UC-04 Resolve a complaint Admin Open complaint, read booking history, add resolution note, close.
UC-05 Review a service Customer After completion, rate 1 to 5 and write optional comment.
8. Acceptance Criteria-A customer can enter 'tap leaking under sink' and see Plumbing, urgency Normal or Same-day, and a price
range.-A new technician cannot receive bookings until admin approval.-Top-ranked technician shown first, and the ranking explanation is visible.-Job cannot be started without the correct OTP.-Completed booking allows exactly one review; technician average rating updates.-Admin dashboard shows correct counts for a seeded dataset of at least 50 bookings.
9. Out of Scope (Version 1)- Mobile app, regional-language voice booking, image-based diagnosis (listed as future work).- Live GPS tracking, real payment gateway, machine learning models.
10. Development Plan (13 December 2026 to 31 January 2027)
Week
Dates
Deliverable
1
2
Dec 13 to Dec 19
Dec 20 to Dec 26
SRS sign-off with guide; database schema; Flask project skeleton; login and roles.
Service catalogue (admin CRUD); technician registration and verification.
3
Dec 27 to Jan 2
Technician skills, availability; customer service browse and search.
4
Jan 3 to Jan 9
Rule-based problem classifier and price estimator with tests on 30 sample texts.
5
6
Jan 10 to Jan 16
Jan 17 to Jan 23
Booking flow, technician matching engine, accept and decline.
OTP start, completion, tracking, reviews, notifications, complaints.
7
Jan 24 to Jan 31
11. Testing Plan
Admin dashboard, testing, bug fixes, report, presentation and deployment.- Unit tests for the classifier (at least 30 sample sentences), matching score and price formula.- Functional tests for each use case (UC-01 to UC-05) with expected results recorded in a table.- Security checks: role-based access, CSRF tokens, and invalid file upload rejection.- User acceptance with 3 to 5 classmates acting as customers and technicians.
