# Electronics Health Records Management System

A desktop electronic health records application built with Python, PyQt6, and PostgreSQL. It provides a graphical interface for managing patient, appointment, and medicine records.

## Features

- Add, view, update, and delete patient records.
- Add and view appointments.
- Add and view medicines.
- Refresh displayed tables from the connected PostgreSQL database.
- Search the displayed record tables.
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
