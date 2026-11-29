# SOEN 342 — Appointment Tracking System

## 1. Project Overview

The Appointment Tracking System is a Python command-line application developed for SOEN 342. It supports healthcare professional availability, appointment booking, medical referrals, and appointment export. SQLite provides local persistence.

## 2. Team Members and Responsibilities

- **Celina Younes** (40311157) — Team Leader
- **Sarah Tannous** (40311155)
- **Lea Saad** (40311764)

## 3. Implemented Features

- Create weekly or monthly availability for healthcare professionals.
- Search for available slots by specialty, professional name, and date range.
- Import availability from CSV and export availability to CSV.
- Book appointments for new or existing patients, with optional resources.
- View stored appointments and close an appointment with additional notes.
- Create medical referrals for existing patients, including an external referring professional; new referrals start with `Pending` status.
- Manage a persistent waiting list for existing patients, including priority updates, slot eligibility, appointment offers, and patient responses.
- Export qualifying appointments to iCalendar (`.ics`) files.
- Persist professionals, patients, availability, appointments, resources, referrals, and waiting-list entries in SQLite.

## 4. Technologies Used

- Python 3.10 or later
- SQLite through Python's standard-library `sqlite3` module
- Python standard-library modules, including `csv`, `dataclasses`, `datetime`, and `pathlib`

The application has no third-party Python package dependencies.

## 5. Prerequisites and Installation

1. Install Python 3.10 or later.
2. Open a terminal in the project root (the directory containing `README.md`).
3. Confirm the Python version:

   ```text
   python --version
   ```

No package installation step is required.

## 6. Running the Application

From the project root, run:

```text
python src/main.py
```

The application initializes the SQLite database at `data/appointments.db` if needed. Run it from the project root so relative CSV and export paths resolve as expected.

## 7. CLI Menu Options

| Option | Action |
|---|---|
| 1 | Make Availability for Healthcare Professional |
| 2 | Search for Availability |
| 3 | Book an Appointment |
| 4 | Export Availabilities to CSV |
| 5 | View Booked Appointments |
| 6 | Import Professional Availability from CSV |
| 7 | Close an Appointment |
| 8 | Export Appointments to iCalendar |
| 9 | Process Medical Referral |
| 10 | Manage Waiting List |
| 0 | Exit |

### Manage Waiting List submenu

Choose option **10** to open the waiting-list submenu:

| Option | Action |
|---|---|
| 1 | Add patient to waiting list |
| 2 | View active waiting-list entries |
| 3 | Change waiting-list priority |
| 4 | Find eligible patients for an available slot |
| 5 | Record an appointment offer and patient response |
| 6 | Return to main menu |

## 8. Example Workflows

### Appointment Booking

1. Create slots with option **1**, or import them with option **6**. The sample file is `data/professional_availability.csv`; when prompted, enter that path from the project root. Its sample dates are November 2–4, 2026; create future slots for current booking and iCalendar demonstrations.
2. Find an unbooked slot with option **2**.
3. Choose option **3**, enter the slot ID, and either provide an existing patient ID or leave it blank to enter a new patient.
4. Select a booking channel and any required resources. The application confirms the appointment and displays its ID.

### Medical Referrals

1. Create or select a patient through the booking workflow first; referral creation requires a patient already stored in SQLite.
2. Choose option **9** and select the patient.
3. Select a local referring professional or enter an external professional. Choose a requested specialty, a local requested professional, or both.
4. Enter the referral type, clinical reason, and priority. The application saves the referral and displays its ID and `Pending` status.

### iCalendar Export

1. Choose option **8**.
2. Select a filter: healthcare professional, patient, or referral type. Provide the corresponding ID or referral type. The referral-type filter uses the appointment's `referral_type` value; it does not export persisted `Referral` records.
3. Enter a start date, or press Enter to use today. Enter an output filename ending in `.ics`, or press Enter for `appointments.ics`.
4. The export includes matching, non-cancelled appointments on or after the selected start date.

### Waiting-List Management

1. Make sure the patient already exists in SQLite. Patients can be created through the appointment-booking workflow using option **3**.
2. Choose **10**, then submenu option **1**. Select the existing patient, enter a requested professional, specialty, or both, provide the preferred start and end dates, and choose a priority: **High**, **Medium**, or **Low**. The application creates a waiting-list entry and displays its ID.
3. Use submenu option **2** to view active entries. Use option **3** to change an active entry's priority.
4. To find matches, choose submenu option **4** and select an available slot. The application displays entries matching the requested professional or specialty and preferred date range, ordered by priority and then creation time.
5. To make an offer, choose submenu option **5**, select an eligible entry and slot, then contact the patient by telephone outside the application. Record the patient's response when prompted.
6. If the patient accepts, the application books through the existing appointment workflow, including its booking validations and resource selection, and marks the waiting-list entry `ACCEPTED` after booking succeeds.
7. If the patient declines, the application records `DECLINED`; the entry is no longer active and no appointment is created. The declined record remains in SQLite.

## 9. SQLite Database Persistence

The default database is `data/appointments.db`. On startup, the application initializes tables without dropping existing data. The database stores patients, professionals, availability slots, appointments, resources and their appointment associations, and referrals. Referrals reference an existing patient; referring-professional details are stored with the referral, so an external professional does not need to be added to the clinic's professional catalog.

The `waitlist_entries` table stores each entry's patient, requested professional and/or specialty, preferred date range, priority, entry and offer statuses, creation and offer timestamps, offered slot ID, and resulting appointment ID. Entries reference existing patients and may reference a clinic professional, availability slot, and appointment.

The database file is ignored by Git. Back it up separately if its contents need to be retained.

## 10. Business Rules and Validation (OCL Requirements)

The implementation enforces the six documented OCL requirements:

1. **No professional double-booking:** overlapping appointments for the same professional and date are rejected unless an existing appointment is cancelled.
2. **No resource double-booking:** a resource cannot be assigned to overlapping appointments on the same date unless the existing appointment is cancelled.
3. **Valid appointment interval:** the start time must be earlier than the end time.
4. **Referring professional required:** a referral cannot be created without one.
5. **Referral target required:** a referral must specify a requested specialty, a requested professional, or both.
6. **Appointment within professional availability:** booking must use a persisted availability slot, and its professional, date, and times must match that slot.

The appointment model references an `AvailabilitySlot` directly; there is no separate availability-period model.

## 11. Project Documentation and UML Artifacts

The `artifacts/` directory contains the project diagrams and supporting documents. Final Iteration 3 artifacts include:

- [Use-case diagram](artifacts/FinalArtifactsToBeEvaluated/useCaseDiagram%20(iteration%203).png)
- [Class diagram](artifacts/FinalArtifactsToBeEvaluated/UMLCLassDiagram%20(Iteration3).png)
- [Domain model](artifacts/FinalArtifactsToBeEvaluated/Domain%20Model%20Final%20Updated%20Version%20(iteration3).pdf)
- [OCL requirements 1–2](<artifacts/FinalArtifactsToBeEvaluated/OCL 1 (iteration3).pdf>) and [OCL requirements 3–6](<artifacts/FinalArtifactsToBeEvaluated/OCL 3-6 (iteration 3).pdf>)
- Use-case descriptions, interaction diagrams, system sequence diagrams, and operation contracts for the documented workflows

Earlier-iteration documents are retained under `artifacts/previousIterationArtifacts/`.

## 12. Manual Testing Instructions

Run the application as described above and use the CLI:

1. **Availability:** use option **1** to create weekly or monthly slots, then option **2** to search. Confirm that filters narrow the results and booked slots are not offered as available.
2. **CSV import/export:** use option **6** with `data/professional_availability.csv`. Confirm the imported, duplicate, and invalid-row counts. Import it again to check duplicate handling. Option **4** exports availability to a CSV file.
3. **Booking and persistence:** book a slot with option **3**, exit, restart the application, and use option **5** to confirm the appointment remains stored.
4. **Business-rule checks:** try booking a slot with an invalid time interval, an unavailable or mismatched slot, an already-booked slot, and a slot/resource combination that overlaps an existing appointment. Confirm the application rejects invalid bookings.
5. **Referral creation:** create a patient through booking, then use option **9** to create referrals with a specialty target, a professional target, and an external referring professional. Confirm the displayed ID and `Pending` status. Use `cancel` during entry to confirm an incomplete referral is not saved.
6. **iCalendar export:** use option **8** with each filter type and open the resulting `.ics` file in a calendar application or text editor. Confirm that cancelled or earlier appointments are excluded.
7. **Waiting-list management:** create an existing patient through option **3**, then use **10 → 1** to add them with a professional or specialty, preferred date range, and priority. Try omitting both requested targets and confirm the entry is rejected. Use **10 → 3** to update priority and **10 → 2** to confirm the active entry reflects it.
8. **Eligibility and offers:** create or identify an available slot within the preferred date range. Use **10 → 4** and confirm matching entries appear in priority order while mismatched professionals/specialties or dates are excluded. Use **10 → 5** to record an offer and a decline; confirm the entry becomes `DECLINED`, disappears from active entries, and creates no appointment. Repeat with another eligible entry and accept; confirm the appointment is booked and the entry becomes `ACCEPTED`.
9. **Waiting-list persistence:** exit and restart the application, then use **10 → 2** to confirm active waiting-list entries remain stored. A declined or accepted entry is inactive but remains recorded in SQLite.
10. **Database inspection:** after exiting the application, open `data/appointments.db` with a SQLite viewer and inspect the relevant tables, including `waitlist_entries`.

These are manual test procedures; no application run or test execution is implied by this README.

## 13. Known Limitations

- Waiting-list offers are initiated by staff for currently available matching slots. Patient telephone contact and offer delivery are outside the application; automatic patient calling and automatic offer delivery are not implemented. Offers are not automatically triggered by appointment cancellations.
- The CLI can create referrals but does not provide a menu to list referrals or change their status.
- The CLI has no appointment-cancellation workflow, although some booking and export logic recognizes the `Cancelled` status.
- Resource records are initialized from a fixed set; the CLI does not manage the resource catalog.
- This is a local command-line application; user authentication and multi-user access are not implemented.
- Payments, invoices, uninsured-service fee tracking, prescription tracking, and electronic transfer to RAMQ or pharmacies are not implemented.
- The repository contains no automated test suite; use the manual procedures above for walkthroughs.
