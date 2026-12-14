CREATE TABLE IF NOT EXISTS patients (
    patient_id SERIAL PRIMARY KEY,
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    date_of_birth DATE NOT NULL,
    gender TEXT NOT NULL CHECK (
        gender IN ('Male', 'Female', 'Other', 'Prefer not to say')
    ),
    phone TEXT,
    address TEXT,
    emergency_contact_name TEXT,
    emergency_contact_phone TEXT,
    registration_date DATE NOT NULL DEFAULT CURRENT_DATE
);

CREATE TABLE IF NOT EXISTS departments (
    department_id SERIAL PRIMARY KEY,
    department_name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS staff (
    staff_id SERIAL PRIMARY KEY,
    department_id INTEGER NOT NULL REFERENCES departments(department_id),
    first_name TEXT NOT NULL,
    last_name TEXT NOT NULL,
    job_title TEXT NOT NULL,
    phone TEXT,
    email TEXT
);

CREATE TABLE IF NOT EXISTS users (
    user_id SERIAL PRIMARY KEY,
    staff_id INTEGER NOT NULL UNIQUE REFERENCES staff(staff_id) ON DELETE CASCADE,
    username TEXT NOT NULL UNIQUE,
    role TEXT NOT NULL CHECK (
        role IN ('Administrator', 'Receptionist', 'Medical Staff', 'Pharmacist')
    ),
    password_hash TEXT NOT NULL
);

INSERT INTO departments (department_name)
VALUES ('General Practice')
ON CONFLICT (department_name) DO NOTHING;

INSERT INTO staff (
    department_id, first_name, last_name, job_title, phone, email
)
SELECT department_id, 'Demo', 'Doctor', 'General Practitioner', '', ''
FROM departments
WHERE department_name = 'General Practice'
AND NOT EXISTS (
    SELECT 1 FROM staff WHERE staff_id = 1
);

CREATE TABLE IF NOT EXISTS appointments (
    appointment_id SERIAL PRIMARY KEY,
    patient_id INTEGER NOT NULL REFERENCES patients(patient_id),
    staff_id INTEGER NOT NULL REFERENCES staff(staff_id),
    appointment_date TIMESTAMP NOT NULL,
    reason TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Scheduled' CHECK (
        status IN ('Scheduled', 'Completed', 'Cancelled')
    )
);

CREATE TABLE IF NOT EXISTS medicines (
    medicine_id SERIAL PRIMARY KEY,
    medicine_name TEXT NOT NULL,
    category TEXT,
    strength TEXT,
    dosage_form TEXT NOT NULL,
    reorder_level INTEGER NOT NULL DEFAULT 0 CHECK (reorder_level >= 0),
    description TEXT
);

CREATE INDEX IF NOT EXISTS idx_patients_name
    ON patients (last_name, first_name);
CREATE INDEX IF NOT EXISTS idx_appointments_patient
    ON appointments (patient_id);
CREATE INDEX IF NOT EXISTS idx_appointments_staff
    ON appointments (staff_id);
CREATE INDEX IF NOT EXISTS idx_appointments_date
    ON appointments (appointment_date);
