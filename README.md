# Electronics Health Records Management System

A desktop electronic health records application built with Python, PyQt6, and PostgreSQL. It provides a graphical interface for managing patient, appointment, and medicine records.

## DPG alignment

This project follows Digital Public Goods principles by using open-source technologies, providing reusable source code and schema, avoiding vendor lock-in, protecting health data, supporting accessibility, and documenting deployment in a reproducible way.

- **Open and reusable:** Python, PyQt6, PostgreSQL, psycopg2, and the project schema use open technologies.
- **Privacy by design:** The GUI excludes password hashes, `.env` contains local-only credentials, and demonstrations should use synthetic records.
- **Accessibility and usability:** Clear labels, keyboard-capable widgets, readable contrast, confirmation dialogs, validation feedback, search, pagination, and consistent CRUD controls.
- **Data quality:** Database constraints, model validation, parameterized SQL, and transaction rollback protect data integrity.
- **Documentation:** Setup, sample use, data model, source structure, and privacy guidance are provided in this repository.

## Features

- Add, view, update, and delete patient records.
- Add and view appointments.
- Add and view medicines.
- Update and delete patient, appointment, and medicine records.
- Show live per-table record totals and an overall database record count on the dashboard.
- Refresh displayed tables from the connected PostgreSQL database.
- Search and paginate displayed record tables; searches apply across all loaded rows.
- Browse other tables in the connected PostgreSQL database.
- Validate record data in the application models.

## Requirements

- Python 3.10 or later.
- PostgreSQL.
- The Python packages listed in `requirements.txt`.

## Setup

1. Clone the repository and change into its directory.
2. Create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

3. Install the dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

4. Create a PostgreSQL database named `ehr_management_system` (or choose another name).
5. Apply the schema to that database:

   ```powershell
   psql -U postgres -d ehr_management_system -f schema.sql
   ```

6. Copy `.env.example` to `.env` and set the connection values for your local PostgreSQL server. The application uses `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, and `DB_PORT`.
7. Start the application:

   ```powershell
   python main.py
   ```

The database user must have permission to read and write the application tables. `schema.sql` is intended for a new database; review it before applying it to an existing one.

## Sample usage

1. Open the **Patients** tab.
2. Enter a name, valid date of birth, and gender; select **Add Patient**.
3. Click a patient row to load it into the form, edit it, and select **Update Patient**.
4. To remove a patient, select its row and choose **Delete Patient**.
5. Open **Appointments**, enter a valid patient and staff ID, date/time, and reason, then select **Schedule Appointment**.
6. Select an appointment row to update its status or delete it.
7. Open **Medicines** to add, update, or delete medicine information.

Example patient input:

```text
First name: Aminata
Last name: Koroma
Date of birth: 1998-05-14
Gender: Female
Phone: +232 76 123456
```

Example appointment input:

```text
Patient ID: 1
Staff ID: 1
Appointment date: 2026-12-18 09:30:00
Reason: Routine consultation
Status: Scheduled
```

## Object-oriented design

- `RecordEntity` is an abstract base class implementing the entity interface.
- `Person` is the hierarchical base for `Patient`, `StaffMember`, and `SystemUser`.
- `Patient(AuditableMixin, Person)` demonstrates multiple inheritance.
- `SystemUser(StaffMember)` demonstrates multilevel inheritance and `super()`.
- Subclasses override `get_summary()` and `to_dict()` to demonstrate polymorphism.
- Properties and private attributes provide encapsulation and validation.
- `PRMSRegistry` demonstrates list/dictionary-based in-memory record management.
- `DatabaseManager` isolates PostgreSQL access and parameterized CRUD operations.

## Project files

- `main.py` — application entry point.
- `gui.py` — PyQt6 user interface.
- `models.py` — domain models and validation.
- `database.py` — PostgreSQL data access.
- `styles.py` — application theme.
- `schema.sql` — initial PostgreSQL table definitions.
- `requirements.txt` — Python dependencies.

## Privacy

This project stores health-related information. Use synthetic data for demonstrations and protect the PostgreSQL database and local `.env` file. Do not commit credentials or real patient information.
