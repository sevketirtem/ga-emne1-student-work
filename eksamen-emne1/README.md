# Dyrepensjonat - animal hotel (Eksamen Emne 1)

**Name:** Sevket Suleyman Irtem
**Course:** Emne 1 Grunnleggende backend-programmering, Modul 3 (Gokstad Akademiet)
**Delivery:** 11 December 2026

## 1. What this is

A small web application for an animal hotel. It stores owners, pets, rooms and stays
in a MySQL database (schema `dyrepensjonat`) and lets the user manage **stays**
through an HTML interface built with Flask and Jinja2:

- list all stays (pet name, owner name and room number come from JOINs),
- add a stay with an HTML form,
- edit a stay,
- delete a stay.

The form data is validated on the server (empty fields, invalid dates, unknown pet or
room, check-out before check-in, and a room that is already booked).

## 2. How to run

Requirements: Python 3 (developed with Python 3.14), MySQL 8.0.16 or newer
(CHECK constraints are only enforced from 8.0.16), and a MySQL user that may create
a database.

1. Open a terminal in this folder and create a virtual environment:

        python -m venv .venv
        .venv\Scripts\Activate.ps1

2. Install the packages:

        pip install flask mysql-connector-python

3. Start MySQL (I used a Docker container named `ga-mysql` on port 3306).
4. Run `database.sql` against the server, for example with DataGrip ("Run SQL Script")
   or `mysql -u USER -p < database.sql`. The script creates the database if it is
   missing, drops and recreates the four tables, and inserts the sample data. It can
   be run again at any time without manual cleanup.
5. Copy `config_local.py.example` to `config_local.py` and fill in host, port, user and
   password. Keep `"database": "dyrepensjonat"`. `config_local.py` holds the password
   and is therefore not part of the ZIP (and is listed in `.gitignore`).
6. Start the app from this folder and open <http://127.0.0.1:5000>:

        python -m flask run --debug

## 3. Files

| File | Purpose |
|---|---|
| `database.sql` | Creates the database, tables, constraints and sample data (re-runnable) |
| `app.py` | Flask start file: routes and error handlers (thin, no SQL) |
| `database.py` | Class `Database`: all SQL, always parameterized (`%s`) |
| `models.py` | Classes `Stay`, `Pet`, `Room`: one object per row |
| `validation.py` | `validate_stay()`: all checks for the add and edit forms |
| `templates/` | Jinja2 templates: `base.html`, `stays.html`, `stay_form.html`, `error.html` |
| `config_local.py.example` | Template for the local database settings |

## 4. How the ER diagram was translated to tables

Each entity became one table with exactly the columns, data types and NOT NULL
settings from the diagram.

| Table | Primary key | Foreign keys | Notes |
|---|---|---|---|
| `owners` | `owner_id` | - | `email` is UNIQUE |
| `pets` | `pet_id` | `owner_id` -> `owners` | one owner has many pets |
| `rooms` | `room_id` | - | `room_number` is UNIQUE, `daily_rate` is DECIMAL(8,2) |
| `stays` | `stay_id` | `pet_id` -> `pets`, `room_id` -> `rooms` | `check_in` and `check_out` are DATE |

- **1-to-many relationships:** the foreign key is always stored on the "many" side
  (`pets.owner_id`, `stays.pet_id`, `stays.room_id`).
- **`stays` links pets and rooms.** A pet can use many rooms over time and a room
  can hold many pets over time, so the stay is its own table with its own key and dates.
- **Table order.** `database.sql` creates `owners` and `rooms` first, then `pets`,
  then `stays`, because a table with a foreign key can only be created after the table
  it points to. The `DROP TABLE IF EXISTS` statements run in the opposite order
  (`stays`, `pets`, `rooms`, `owners`) because a table that is referenced cannot be
  dropped while a child table still points to it. This is what makes the script
  re-runnable.
- **Sample data:** 6 owners, 6 rooms, 8 pets and 12 stays. No room is used by two pets
  on the same date, so the sample data does not break business rule 5.

**Deviations and additions (not shown in the diagram):**

1. `AUTO_INCREMENT` on all primary keys, so the application never has to invent an ID.
2. `UNIQUE` on `owners.email` and `rooms.room_number` (one e-mail per owner, no two
   rooms with the same number). `phone` is not unique because family members can share a number.
3. `CHECK (check_out >= check_in)` on `stays` and `CHECK (daily_rate >= 0)` on `rooms`.
   A same-day stay is allowed.
4. Foreign keys use `ON DELETE RESTRICT ON UPDATE RESTRICT`: an owner with pets, or a pet
   or room with stays, cannot be deleted, so history is kept.
5. Table engine InnoDB and character set `utf8mb4`.

None of these change the structure of the diagram. They only add rules.

## 5. Application structure and decisions

**Request path (example: add a stay).** Browser submits the form (POST `/stays/add`) ->
Flask route `add_stay` in `app.py` -> `validate_stay()` checks the input (it asks
`Database` whether the pet and room exist and whether the room is free) -> if there
are errors the form is shown again with the messages and the typed values (HTTP 400) ->
otherwise `Database.insert_stay()` runs a parameterized INSERT and calls `commit()` ->
the route redirects with status 303 to the list, which is read with a JOIN query and
rendered by Jinja2.

**Decisions:**

- **Classes.** All SQL is in `Database`; route functions only read the request, call
  `validate_stay()` / `Database` and return a response. Rows are turned into objects
  (`Stay`, `Pet`, `Room`).
- **Parameterized SQL only.** Values are sent separately from the SQL text, so user input
  cannot change the query. There is no string concatenation in SQL.
- **INNER JOIN for the list.** All three foreign keys are NOT NULL, so every stay has a
  pet, an owner and a room, and no row can be lost.
- **POST for changes.** Add, edit and delete change data, so they use POST. Opening the
  delete address in the browser (GET) returns 405. After a successful change the app
  redirects with 303 (Post/Redirect/Get), so refreshing the page does not repeat the change.
- **One form for add and edit,** and one `validate_stay()` for both. When editing, the
  stay being edited is excluded from the overlap check, so it never conflicts with itself.
- **Room overlap rule (my decision).** Business rule 5 says a room cannot be used by two
  pets at the same time, but it does not say whether one pet may leave on the same day
  another arrives. I chose the strict rule: **both the check-in day and the check-out day
  count as occupied.** Two stays in the same room overlap if
  `existing.check_in <= new.check_out AND existing.check_out >= new.check_in`.
  Reasons: it is simple to state and test, it leaves time to clean the room, and a refused
  booking is easy to fix by choosing another date while a double booking in real life is not.
  The cost is that a same-day hand-over is rejected (see limitations).
- **Validation.** Required fields, whole-number IDs that exist in the database, dates in the
  format `YYYY-MM-DD` and in a realistic range (years 2000-2100, because MySQL cannot store
  very old years), check-out not before check-in, and the room overlap. HTML attributes such
  as `required` help the user but are not trusted: the server checks everything again.
- **Errors.** Invalid input -> 400 with a clear message and the form refilled. Unknown stay
  or page -> 404 page. Database error (for example the server is down) -> 503 page with a
  short message; the technical detail goes to the log only.
- **XSS.** Jinja2 escapes `{{ }}` output automatically, and `|safe` is never used.

## 6. Test cases

Each test was run against the application started with `python -m flask run --debug`
and the data from a fresh run of `database.sql`.

| # | Test | Expected | Actual |
|---|---|---|---|
| 1 | Add a valid stay: Luna (Ingrid Berg), room C2, 2026-12-20 to 2026-12-23 | Redirect (303) to the list, message "Stay added.", 13 rows | As expected (new stay got `stay_id` 13) |
| 2 | Add a stay in an occupied room: Max, room A1, 2026-11-04 to 2026-11-05 (A1 is taken 2026-11-02 to 2026-11-06) | 400, message "The room is already booked for part of that period.", typed values kept, nothing saved | As expected |
| 3 | Same room and dates as test 1 again (overlaps the stay just saved) | 400, same booked message | As expected |
| 4 | Send empty fields directly with `curl` (bypasses the browser): `pet_id=&room_id=&check_in=&check_out=` | 400 and four messages (pet, room, check-in, check-out required) | As expected |
| 5 | Send an impossible date with `curl`: `check_in=2026-02-30` | 400, "Check-in must be a valid date (YYYY-MM-DD, years 2000-2100)." | As expected |
| 6 | Edit the new stay and save without changing anything | Saved (303, "Stay updated."), the stay does not conflict with itself | As expected |
| 7 | Edit the new stay: check-out changed to 2026-12-22 | Saved, the list shows 2026-12-22 | As expected |
| 8 | Edit the new stay: change the room to A1 (Daisy has A1 on 2026-12-20 to 2026-12-27) | 400, booked message, the stay is unchanged | As expected |
| 9 | Delete the new stay (confirm the dialog) | 303, message "Stay deleted.", back to 12 rows | As expected |
| 10 | Open `/stays/999/edit` (no such stay) | 404 page "Not found: that page or stay does not exist." | As expected |
| 11 | Open `/stays/1/delete` with GET | 405 Method Not Allowed (delete is POST only) | As expected |
| 12 | Database level (DataGrip, direct SQL): duplicate e-mail; pet with `owner_id` 999; stay with check-out before check-in; delete owner 1 who has pets | Error 1062 (UNIQUE); 1452 (foreign key); 3819 (CHECK); 1451 (RESTRICT) | All four errors, as expected |
| 13 | Run `database.sql` a second time after adding a test owner | No errors; data is back to 6 owners, 6 rooms, 8 pets, 12 stays | As expected |
| 14 | Add a stay with check-in 2026-12-10 and check-out 2026-12-05 (Bella, room A2) | 400, "Check-out cannot be before check-in.", typed values kept | As expected |
| 15 | Stop MySQL (`docker stop ga-mysql`) and submit the add form | 503 with a short message and no traceback for the user; details only in the log | HTTP 503; log line `Database error: 2003 (HY000): Can't connect to MySQL server on 'localhost:3306' (10061)`. After `docker start ga-mysql` the list worked again without restarting Flask |
| 16 | Open `/stays/` (with a trailing slash) | The list page (200) | First run: 404, because the route was written as `/stays` and Flask treats `/stays/` as a different address. Fixed with `app.url_map.strict_slashes = False`; after the fix 200 |

## 7. Known bugs and limitations

- **Same-day hand-over is not allowed** because of the strict overlap rule (section 5).
- **The same pet can be booked in two rooms on the same dates.** Business rules only restrict
  rooms; a check per pet could be added the same way.
- **Race condition:** two users saving at the same moment could both pass the overlap check
  before either has saved. A transaction with row locking would be needed in production.
- Only stays can be managed in the web interface. Owners, pets and rooms exist in the
  database but have no pages.
- No login and no CSRF protection. `app.secret_key` is a fixed development value in
  `app.py` and should come from configuration in production.
- Past dates are accepted (nothing says a stay must start in the future), and there is
  no paging of the list.
- The browser shows date inputs in its own locale (for example day.month.year), while the
  server expects `YYYY-MM-DD` from the form; the date picker handles this, but typing dates
  by hand in the wrong order gives a different date than intended.
- It runs on the Flask development server. Production needs a proper WSGI server.

## 8. AI use and reflection

**How AI was used.** I used Claude (in a claude.ai project for this course) as a step-by-step
guide. It proposed the structure and the code for `database.sql`, the `Database` class, the
models, the validation module, the routes and the templates, and it suggested test cases and
the Git commands. I ran everything myself in PowerShell, PyCharm, DataGrip and the browser.

**What it contributed.** Draft code, explanations of why each part exists (for example why
tables are dropped in reverse order, why SQL values are passed separately, why delete is
POST only), the overlap rule options, and test ideas such as sending requests with `curl` to
bypass the browser.

**How it affected the final solution.** The class structure (`Database`, `validation.py`,
thin routes), the strict overlap rule and the 303/PRG pattern came from AI proposals that I
accepted after running and testing them. The same patterns were used in the course exercises (Okt 11-13), which I also did with the AI's guidance.

**What I checked or changed myself.** The AI wrote the code and guided me step by step. It based its suggestions and checks on the course plan, the slides and what Tomas and Ørjan said in class, and I did all of these checks. I did not write the code myself: I copied it, ran it and checked the results. I used the PyCharm terminal a lot, and the database console in DataGrip (connected as world@localhost) to look at the data. The database runs in the Docker container `ga-mysql`. Every time I came back to the work during the two weeks, I first checked in Docker Desktop that the container was running (green). I ran all the tests in section 6 myself, in the browser, with curl and in DataGrip, and wrote down what I saw. I understood the general idea: how the page works, how the browser sends data to Flask, and how Flask gets the data from the database and shows it.

**Mistakes and limits I noticed.**

- The AI gave wrong counts more than once (for example the number of lines and files in a
  listing). I learned to read the number from the real output instead of trusting it.
- Earlier in the course it gave a wrong line number copied from terminal output, which made me
  overwrite the wrong line; I found it by listing the lines with `Select-String`.
- Its test instructions used ISO dates (2026-12-10) while my browser shows day.month.year, so
  I first typed the wrong date. The application behaved correctly, but the instruction was not
  clear. Lesson: check the real behaviour in the real browser.
- It once put code fences inside a larger code block, which cut the block short, so my first
  copy-and-paste of a long file was incomplete. It cannot see my screen, so problems like this
  only showed up when I pasted the output back. Every step needed to be verified by me.

I understand the general idea of the project. I am going through the code line by line so that I can explain it in the video.
