import os
import psycopg2
from psycopg2 import sql
from dotenv import load_dotenv
from models import Patient, Appointment, Medicine

load_dotenv()


class DatabaseManager:
    """Handles PostgreSQL connections and parameterized CRUD operations."""

    def __init__(self):
        self.conn = psycopg2.connect(
            dbname=os.getenv("DB_NAME", "ehr_management_system"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD", ""),
            host=os.getenv("DB_HOST", "localhost"),
            port=os.getenv("DB_PORT", "5432"),
        )

    def close(self):
        if self.conn and not self.conn.closed:
            self.conn.close()

    # ---------------- PATIENTS CRUD ----------------
    def get_all_patients(self) -> list[Patient]:
        query = """
            SELECT patient_id, first_name, last_name, date_of_birth, gender,
                   phone, address, emergency_contact_name, emergency_contact_phone,
                   registration_date
            FROM patients
            ORDER BY patient_id ASC;
        """
        with self.conn.cursor() as cur:
            cur.execute(query)
            return [Patient.from_db_row(row) for row in cur.fetchall()]

    def add_patient(self, patient: Patient) -> int:
        query = """
            INSERT INTO patients (
                first_name, last_name, date_of_birth, gender, phone,
                address, emergency_contact_name, emergency_contact_phone
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            RETURNING patient_id;
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    query,
                    (
                        patient.first_name,
                        patient.last_name,
                        patient.date_of_birth,
                        patient.gender,
                        patient.phone or None,
                        patient.address or None,
                        patient.emergency_contact_name or None,
                        patient.emergency_contact_phone or None,
                    ),
                )
                row = cur.fetchone()
                new_id = int(row[0]) if row else 0
                self.conn.commit()
                patient.entity_id = new_id
                return new_id
        except Exception:
            self.conn.rollback()
            raise

    def update_patient(self, patient: Patient) -> None:
        query = """
            UPDATE patients
            SET first_name = %s,
                last_name = %s,
                date_of_birth = %s,
                gender = %s,
                phone = %s,
                address = %s,
                emergency_contact_name = %s,
                emergency_contact_phone = %s
            WHERE patient_id = %s;
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    query,
                    (
                        patient.first_name,
                        patient.last_name,
                        patient.date_of_birth,
                        patient.gender,
                        patient.phone or None,
                        patient.address or None,
                        patient.emergency_contact_name or None,
                        patient.emergency_contact_phone or None,
                        patient.entity_id,
                    ),
                )
                self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise

    def delete_patient(self, patient_id: int) -> None:
        try:
            with self.conn.cursor() as cur:
                cur.execute("DELETE FROM patients WHERE patient_id = %s;", (patient_id,))
                self.conn.commit()
        except Exception:
            self.conn.rollback()
            raise

    # ---------------- APPOINTMENTS CRUD ----------------
    def get_all_appointments(self) -> list[Appointment]:
        query = """
            SELECT appointment_id, patient_id, staff_id,
                   appointment_date, reason, status
            FROM appointments
            ORDER BY appointment_id ASC;
        """
        with self.conn.cursor() as cur:
            cur.execute(query)
            return [Appointment.from_db_row(row) for row in cur.fetchall()]

    def add_appointment(self, appt: Appointment) -> int:
        query = """
            INSERT INTO appointments (patient_id, staff_id, appointment_date, reason, status)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING appointment_id;
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    query,
                    (
                        appt.patient_id,
                        appt.staff_id,
                        appt.appointment_date,
                        appt.reason,
                        appt.status,
                    ),
                )
                row = cur.fetchone()
                new_id = int(row[0]) if row else 0
                self.conn.commit()
                appt.entity_id = new_id
                return new_id
        except Exception:
            self.conn.rollback()
            raise

    # ---------------- MEDICINES CRUD ----------------
    def get_all_medicines(self) -> list[Medicine]:
        query = """
            SELECT medicine_id, medicine_name, category, strength,
                   dosage_form, reorder_level, description
            FROM medicines
            ORDER BY medicine_id ASC;
        """
        with self.conn.cursor() as cur:
            cur.execute(query)
            return [Medicine.from_db_row(row) for row in cur.fetchall()]

    def add_medicine(self, med: Medicine) -> int:
        query = """
            INSERT INTO medicines (
                medicine_name, category, strength, dosage_form, reorder_level, description
            )
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING medicine_id;
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    query,
                    (
                        med.medicine_name,
                        med.category or None,
                        med.strength or None,
                        med.dosage_form,
                        med.reorder_level,
                        med.description or None,
                    ),
                )
                row = cur.fetchone()
                new_id = int(row[0]) if row else 0
                self.conn.commit()
                med.entity_id = new_id
                return new_id
        except Exception:
            self.conn.rollback()
            raise

    def get_database_tables(self) -> list[tuple[str, str]]:
        query = """
            SELECT table_schema, table_name
            FROM information_schema.tables
            WHERE table_type = 'BASE TABLE'
              AND table_schema NOT IN ('pg_catalog', 'information_schema')
            ORDER BY table_schema, table_name;
        """
        try:
            with self.conn.cursor() as cur:
                cur.execute(query)
                return cur.fetchall()
        except Exception:
            self.conn.rollback()
            raise

    def get_table_data(
        self, schema_name: str, table_name: str
    ) -> tuple[list[str], list[tuple]]:
        try:
            with self.conn.cursor() as cur:
                cur.execute(
                    """
                    SELECT column_name
                    FROM information_schema.columns
                    WHERE table_schema = %s AND table_name = %s
                    ORDER BY ordinal_position;
                    """,
                    (schema_name, table_name),
                )
                columns = [
                    row[0] for row in cur.fetchall() if row[0] != "password_hash"
                ]
                if not columns:
                    return [], []

                query = sql.SQL("SELECT {} FROM {}.{}").format(
                    sql.SQL(", ").join(sql.Identifier(column) for column in columns),
                    sql.Identifier(schema_name),
                    sql.Identifier(table_name),
                )
                cur.execute(query)
                return columns, cur.fetchall()
        except Exception:
            self.conn.rollback()
            raise
