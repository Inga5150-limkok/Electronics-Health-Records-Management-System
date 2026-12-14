import sys
from datetime import datetime
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QGridLayout,
    QTabWidget,
    QLineEdit,
    QComboBox,
    QSpinBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QMessageBox,
    QHeaderView,
    QLabel,
    QFrame,
    QGroupBox,
    QScrollArea,
    QSizePolicy,
)
from PyQt6.QtCore import Qt
from models import Patient, Appointment, Medicine, PRMSRegistry
from database import DatabaseManager
from styles import CLINICAL_TEAL_QSS


class PRMSMainWindow(QMainWindow):
    """Main PyQt6 desktop interface for the Electronic Health Records system."""

    PAGE_SIZE = 10

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Electronic Health Records Management System")
        self.resize(1360, 760)
        self.setMinimumSize(980, 680)

        self.registry = PRMSRegistry()
        try:
            self.db = DatabaseManager()
        except Exception as exc:
            QMessageBox.critical(
                self,
                "Database Connection Error",
                f"Could not connect to PostgreSQL (ehr_management_system):\n{exc}",
            )
            sys.exit(1)

        try:
            self.database_tables = self.db.get_database_tables()
        except Exception as exc:
            self.database_tables = [
                ("public", "patients"),
                ("public", "appointments"),
                ("public", "medicines"),
            ]
            QMessageBox.warning(
                self,
                "Dashboard Summary Error",
                f"Could not discover all database tables:\n{exc}",
            )

        self.selected_patient_id: int | None = None
        self.selected_appointment_id: int | None = None
        self.selected_medicine_id: int | None = None
        self.table_searches: dict[QTableWidget, QLineEdit] = {}
        self.table_records: dict[QTableWidget, list[list[str]]] = {}
        self.table_page_indices: dict[QTableWidget, int] = {}
        self.table_page_controls: dict[
            QTableWidget, tuple[QPushButton, QLabel, QPushButton]
        ] = {}
        self.database_table_widgets: dict[tuple[str, str], QTableWidget] = {}
        self.database_table_errors: dict[tuple[str, str], QLabel] = {}

        central_widget = QWidget()
        central_widget.setObjectName("mainContainer")
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(18, 12, 18, 14)
        main_layout.setSpacing(8)

        header_frame = QFrame()
        header_frame.setObjectName("appHeader")
        header_layout = QHBoxLayout(header_frame)
        header_layout.setContentsMargins(18, 9, 18, 9)
        header_layout.setSpacing(14)

        brand_mark = QLabel("EHR")
        brand_mark.setObjectName("appMark")
        brand_mark.setAlignment(Qt.AlignmentFlag.AlignCenter)
        header_layout.addWidget(brand_mark)
        title_layout = QVBoxLayout()
        title = QLabel("Electronic Health Records Management System")
        title.setObjectName("appTitle")
        subtitle = QLabel("Patient, appointment and medicine records in one place")
        subtitle.setObjectName("appSubtitle")
        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)
        header_layout.addLayout(title_layout)
        header_layout.addStretch()

        status_layout = QVBoxLayout()
        status_layout.setSpacing(7)
        connection_badge = QLabel("ehr_management_system  |  CONNECTED")
        connection_badge.setObjectName("connectionBadge")
        connection_badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        today = QLabel(datetime.now().strftime("%A, %d %B %Y"))
        today.setObjectName("headerDate")
        today.setAlignment(Qt.AlignmentFlag.AlignRight)
        status_layout.addWidget(connection_badge)
        status_layout.addWidget(today)
        header_layout.addLayout(status_layout)
        main_layout.addWidget(header_frame)

        self._build_dashboard_summary(main_layout)

        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.setUsesScrollButtons(True)
        main_layout.addWidget(self.tabs)
        self._apply_theme()

        self._build_patients_tab()
        self._build_appointments_tab()
        self._build_medicines_tab()
        self._build_database_table_tabs()

        self.load_all_data()

    def _apply_theme(self):
        self.setStyleSheet(CLINICAL_TEAL_QSS)

    def _build_dashboard_summary(self, parent_layout: QVBoxLayout):
        heading = QHBoxLayout()
        title = QLabel("DATABASE OVERVIEW")
        title.setObjectName("dashboardTitle")
        self.dashboard_total = QLabel("— total records")
        self.dashboard_total.setObjectName("dashboardTotal")
        heading.addWidget(title)
        heading.addStretch()
        heading.addWidget(self.dashboard_total)
        parent_layout.addLayout(heading)

        self.summary_labels: dict[tuple[str, str], QLabel] = {}
        self.summary_cards: dict[tuple[str, str], QFrame] = {}
        self.summary_details: dict[tuple[str, str], QLabel] = {}
        summary_scroll = QScrollArea()
        summary_scroll.setObjectName("summaryScrollArea")
        summary_scroll.setWidgetResizable(True)
        summary_scroll.setFrameShape(QFrame.Shape.NoFrame)
        summary_scroll.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )
        summary_scroll.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        summary_scroll.setFixedHeight(72)

        summary_content = QWidget()
        summary_row = QHBoxLayout(summary_content)
        summary_row.setContentsMargins(0, 0, 0, 0)
        summary_row.setSpacing(8)
        for index, (schema_name, table_name) in enumerate(self.database_tables):
            key = (schema_name, table_name)
            card = QFrame()
            card.setObjectName("dashboardStatCard")
            card.setProperty("accent", index % 5)
            card.setMinimumSize(132, 56)
            card.setSizePolicy(
                QSizePolicy.Policy.Expanding,
                QSizePolicy.Policy.Fixed,
            )
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(9, 5, 7, 5)
            card_layout.setSpacing(2)

            name = QLabel(table_name.replace("_", " ").title())
            name.setObjectName("dashboardCardTitle")
            name.setToolTip(f"{schema_name}.{table_name}")
            name.setWordWrap(False)
            if schema_name != "public":
                name.setText(f"{name.text()}  /  {schema_name}")
            count_row = QHBoxLayout()
            count = QLabel("—")
            count.setObjectName("statValue")
            detail = QLabel("records")
            detail.setObjectName("dashboardCardDetail")
            count_row.addWidget(count)
            count_row.addWidget(detail)
            count_row.addStretch()
            card_layout.addWidget(name)
            card_layout.addLayout(count_row)

            summary_row.addWidget(card)
            self.summary_labels[key] = count
            self.summary_cards[key] = card
            self.summary_details[key] = detail
        summary_scroll.setWidget(summary_content)
        parent_layout.addWidget(summary_scroll)

    def refresh_dashboard_summary(self) -> list[str]:
        errors = []
        total_records = 0
        counted_tables = 0
        for key, count_label in self.summary_labels.items():
            schema_name, table_name = key
            try:
                count = self.db.get_table_count(schema_name, table_name)
                count_label.setText(f"{count:,}")
                self.summary_details[key].setText(
                    "record" if count == 1 else "records"
                )
                count_label.setToolTip(f"{count:,} records in {schema_name}.{table_name}")
                self.summary_cards[key].setToolTip(
                    f"{schema_name}.{table_name}: {count:,} records"
                )
                total_records += count
                counted_tables += 1
            except Exception as exc:
                count_label.setText("!")
                self.summary_details[key].setText("unavailable")
                count_label.setToolTip(f"Could not count {schema_name}.{table_name}: {exc}")
                errors.append(f"{schema_name}.{table_name}: {exc}")

        total_text = f"{total_records:,} records counted across {counted_tables} tables"
        if errors:
            total_text += f" | {len(errors)} unavailable"
        self.dashboard_total.setText(total_text)
        return errors

    def _refresh_dashboard_after_write(self):
        errors = self.refresh_dashboard_summary()
        if errors:
            QMessageBox.warning(
                self,
                "Dashboard Summary Error",
                "Record saved, but some table totals could not be refreshed:\n"
                + "\n".join(errors),
            )

    # =========================================================
    # TAB 1: PATIENTS (FULL CRUD: CREATE, READ, UPDATE, DELETE)
    # =========================================================
    def _build_patients_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        form_group = QGroupBox("Patient details")
        form_layout = QGridLayout(form_group)
        form_layout.setHorizontalSpacing(14)
        form_layout.setVerticalSpacing(8)
        self.p_first_name = QLineEdit()
        self.p_last_name = QLineEdit()
        self.p_dob = QLineEdit()
        self.p_dob.setPlaceholderText("YYYY-MM-DD")

        self.p_gender = QComboBox()
        self.p_gender.addItems(list(Patient.VALID_GENDERS))

        self.p_phone = QLineEdit()
        self.p_address = QLineEdit()
        self.p_ec_name = QLineEdit()
        self.p_ec_phone = QLineEdit()

        form_layout.addWidget(QLabel("First name *"), 0, 0)
        form_layout.addWidget(self.p_first_name, 0, 1)
        form_layout.addWidget(QLabel("Date of birth *"), 0, 2)
        form_layout.addWidget(self.p_dob, 0, 3)
        form_layout.addWidget(QLabel("Phone"), 0, 4)
        form_layout.addWidget(self.p_phone, 0, 5)
        form_layout.addWidget(QLabel("Emergency contact"), 0, 6)
        form_layout.addWidget(self.p_ec_name, 0, 7)
        form_layout.addWidget(QLabel("Last name *"), 1, 0)
        form_layout.addWidget(self.p_last_name, 1, 1)
        form_layout.addWidget(QLabel("Gender *"), 1, 2)
        form_layout.addWidget(self.p_gender, 1, 3)
        form_layout.addWidget(QLabel("Address"), 1, 4)
        form_layout.addWidget(self.p_address, 1, 5)
        form_layout.addWidget(QLabel("Emergency phone"), 1, 6)
        form_layout.addWidget(self.p_ec_phone, 1, 7)
        for column in (1, 3, 5, 7):
            form_layout.setColumnStretch(column, 1)
        layout.addWidget(form_group)

        btn_row = QHBoxLayout()
        btn_add = QPushButton("Add Patient")
        btn_update = QPushButton("Update Selected")
        btn_delete = QPushButton("Delete Selected")
        btn_clear = QPushButton("Clear Form")
        btn_add.setObjectName("primaryButton")
        btn_delete.setObjectName("dangerButton")

        btn_add.clicked.connect(self.handle_add_patient)
        btn_update.clicked.connect(self.handle_update_patient)
        btn_delete.clicked.connect(self.handle_delete_patient)
        btn_clear.clicked.connect(self.clear_patient_form)

        for btn in (btn_add, btn_update, btn_delete, btn_clear):
            btn_row.addWidget(btn)
        layout.addLayout(btn_row)

        self.patients_table = QTableWidget()
        self._configure_data_table(self.patients_table)
        self.patients_table.setColumnCount(9)
        self.patients_table.setHorizontalHeaderLabels(
            [
                "ID",
                "First Name",
                "Last Name",
                "DOB",
                "Gender",
                "Phone",
                "Address",
                "Emergency Contact",
                "Emergency Phone",
            ]
        )
        for column, width in enumerate((62, 115, 115, 108, 132, 140, 190, 160, 145)):
            self.patients_table.setColumnWidth(column, width)
        self.patients_table.setMinimumHeight(210)
        self.patients_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Interactive
        )
        self.patients_table.horizontalHeader().setStretchLastSection(True)
        self.patients_table.cellClicked.connect(self.on_patient_row_clicked)
        self._add_table_heading(
            layout,
            "Patient directory",
            "Select a record to review or update its details.",
            self.patients_table,
            "Search patients by name, ID, phone or address...",
            self.load_patients,
        )
        layout.addWidget(self.patients_table, 1)

        self.tabs.addTab(tab, "Patients")

    def on_patient_row_clicked(self, row: int, _col: int):
        self.selected_patient_id = int(self.patients_table.item(row, 0).text())
        self.p_first_name.setText(self.patients_table.item(row, 1).text())
        self.p_last_name.setText(self.patients_table.item(row, 2).text())
        self.p_dob.setText(self.patients_table.item(row, 3).text())
        self.p_gender.setCurrentText(self.patients_table.item(row, 4).text())
        self.p_phone.setText(self.patients_table.item(row, 5).text())
        self.p_address.setText(self.patients_table.item(row, 6).text())
        self.p_ec_name.setText(self.patients_table.item(row, 7).text())
        self.p_ec_phone.setText(self.patients_table.item(row, 8).text())

    def clear_patient_form(self):
        self.selected_patient_id = None
        for field in (
            self.p_first_name,
            self.p_last_name,
            self.p_dob,
            self.p_phone,
            self.p_address,
            self.p_ec_name,
            self.p_ec_phone,
        ):
            field.clear()
        self.p_gender.setCurrentIndex(0)

    def handle_add_patient(self):
        try:
            patient = Patient(
                first_name=self.p_first_name.text(),
                last_name=self.p_last_name.text(),
                date_of_birth=self.p_dob.text().strip(),
                gender=self.p_gender.currentText(),
                phone=self.p_phone.text(),
                address=self.p_address.text(),
                emergency_contact_name=self.p_ec_name.text(),
                emergency_contact_phone=self.p_ec_phone.text(),
            )
            new_id = self.db.add_patient(patient)
            self.registry.add_record(new_id, patient)
            self.clear_patient_form()
            self.table_searches[self.patients_table].clear()
            self.load_patients()
            self._refresh_dashboard_after_write()
            self.db.sync_sequence("patients", "patient_id")
            self._show_last_table_page(self.patients_table)
            QMessageBox.information(self, "Success", f"Added {patient.get_summary()}")
        except Exception as exc:
            QMessageBox.warning(self, "Validation / Database Error", str(exc))

    def handle_update_patient(self):
        if self.selected_patient_id is None:
            QMessageBox.warning(self, "No Selection", "Click a patient row first.")
            return
        try:
            patient = Patient(
                patient_id=self.selected_patient_id,
                first_name=self.p_first_name.text(),
                last_name=self.p_last_name.text(),
                date_of_birth=self.p_dob.text().strip(),
                gender=self.p_gender.currentText(),
                phone=self.p_phone.text(),
                address=self.p_address.text(),
                emergency_contact_name=self.p_ec_name.text(),
                emergency_contact_phone=self.p_ec_phone.text(),
            )
            self.db.update_patient(patient)
            self.registry.update_record(self.selected_patient_id, patient)
            self.clear_patient_form()
            self.load_patients()
            self._refresh_dashboard_after_write()
            self._show_last_table_page(self.patients_table)
            QMessageBox.information(self, "Updated", f"Updated {patient.get_summary()}")
        except Exception as exc:
            QMessageBox.warning(self, "Update Error", str(exc))

    def handle_delete_patient(self):
        if self.selected_patient_id is None:
            QMessageBox.warning(self, "No Selection", "Click a patient row first.")
            return
        confirm = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Delete Patient #{self.selected_patient_id}?",
        )
        if confirm == QMessageBox.StandardButton.Yes:
            try:
                self.db.delete_patient(self.selected_patient_id)
                self.registry.delete_record(self.selected_patient_id, Patient)
                self.clear_patient_form()
                self.load_patients()
                self._refresh_dashboard_after_write()
                self._show_last_table_page(self.patients_table)
                QMessageBox.information(self, "Deleted", "Patient record removed.")
            except Exception as exc:
                QMessageBox.warning(
                    self,
                    "Delete Restricted",
                    f"Cannot delete patient with existing appointments/records:\n{exc}",
                )

    def load_patients(self):
        patients = self.db.get_all_patients()
        records = []
        for p in patients:
            if p.entity_id is not None:
                self.registry.add_record(p.entity_id, p)
            records.append(
                [
                    str(p.entity_id),
                    p.first_name,
                    p.last_name,
                    p.date_of_birth.isoformat(),
                    p.gender,
                    p.phone,
                    p.address,
                    p.emergency_contact_name,
                    p.emergency_contact_phone,
                ]
            )
        self._set_table_records(self.patients_table, records)

    # =========================================================
    # TAB 2: APPOINTMENTS
    # =========================================================
    def _build_appointments_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        form_group = QGroupBox("Appointment details")
        form_layout = QGridLayout(form_group)
        form_layout.setHorizontalSpacing(14)
        form_layout.setVerticalSpacing(8)
        self.a_patient_id = QSpinBox()
        self.a_patient_id.setMinimum(1)
        self.a_patient_id.setMaximum(999999)

        self.a_staff_id = QSpinBox()
        self.a_staff_id.setMinimum(1)
        self.a_staff_id.setMaximum(999999)
        self.a_staff_id.setValue(1)

        self.a_date = QLineEdit()
        self.a_date.setPlaceholderText("YYYY-MM-DD HH:MM:SS (e.g. 2026-11-20 09:30:00)")
        self.a_reason = QLineEdit()
        self.a_status = QComboBox()
        self.a_status.addItems(Appointment.VALID_STATUSES)

        form_layout.addWidget(QLabel("Patient ID *"), 0, 0)
        form_layout.addWidget(self.a_patient_id, 0, 1)
        form_layout.addWidget(QLabel("Staff ID *"), 0, 2)
        form_layout.addWidget(self.a_staff_id, 0, 3)
        form_layout.addWidget(QLabel("Appointment date *"), 1, 0)
        form_layout.addWidget(self.a_date, 1, 1)
        form_layout.addWidget(QLabel("Reason *"), 1, 2)
        form_layout.addWidget(self.a_reason, 1, 3)
        form_layout.addWidget(QLabel("Status"), 2, 0)
        form_layout.addWidget(self.a_status, 2, 1)
        form_layout.setColumnStretch(1, 1)
        form_layout.setColumnStretch(3, 1)
        layout.addWidget(form_group)

        appointment_buttons = QHBoxLayout()
        btn_add = QPushButton("Schedule Appointment")
        btn_add.setObjectName("primaryButton")
        btn_add.clicked.connect(self.handle_add_appointment)
        btn_update = QPushButton("Update Appointment")
        btn_update.clicked.connect(self.handle_update_appointment)
        btn_delete = QPushButton("Delete Appointment")
        btn_delete.setObjectName("dangerButton")
        btn_delete.clicked.connect(self.handle_delete_appointment)
        btn_clear = QPushButton("Clear")
        btn_clear.clicked.connect(self.clear_appointment_form)
        appointment_buttons.addWidget(btn_add)
        appointment_buttons.addWidget(btn_update)
        appointment_buttons.addWidget(btn_delete)
        appointment_buttons.addWidget(btn_clear)
        layout.addLayout(appointment_buttons)

        self.appointments_table = QTableWidget()
        self._configure_data_table(self.appointments_table)
        self.appointments_table.setColumnCount(6)
        self.appointments_table.setHorizontalHeaderLabels(
            ["ID", "Patient ID", "Staff ID", "Date", "Reason", "Status"]
        )
        for column, width in enumerate((72, 110, 100, 190, 300, 130)):
            self.appointments_table.setColumnWidth(column, width)
        self.appointments_table.cellClicked.connect(self.on_appointment_row_clicked)
        self.appointments_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Interactive
        )
        self.appointments_table.setMinimumHeight(210)
        self.appointments_table.horizontalHeader().setStretchLastSection(True)
        self._add_table_heading(
            layout,
            "Appointment schedule",
            "Keep upcoming visits and their status easy to review.",
            self.appointments_table,
            "Search appointments by ID, patient, date or reason...",
            self.load_appointments,
        )
        layout.addWidget(self.appointments_table, 1)

        self.tabs.addTab(tab, "Appointments")

    def handle_add_appointment(self):
        try:
            appointment = Appointment(
                patient_id=self.a_patient_id.value(),
                staff_id=self.a_staff_id.value(),
                appointment_date=datetime.fromisoformat(self.a_date.text().strip()),
                reason=self.a_reason.text(),
            )
            self.db.add_appointment(appointment)
            self.clear_appointment_form()
            self.table_searches[self.appointments_table].clear()
            self.load_appointments()
            self._refresh_dashboard_after_write()
            self.db.sync_sequence("appointments", "appointment_id")
            self._show_last_table_page(self.appointments_table)
            QMessageBox.information(self, "Success", appointment.get_summary())
        except Exception as exc:
            QMessageBox.warning(self, "Appointment Error", str(exc))

    def on_appointment_row_clicked(self, row: int, _col: int):
        self.selected_appointment_id = int(
            self.appointments_table.item(row, 0).text()
        )
        self.a_patient_id.setValue(
            int(self.appointments_table.item(row, 1).text())
        )
        self.a_staff_id.setValue(int(self.appointments_table.item(row, 2).text()))
        self.a_date.setText(self.appointments_table.item(row, 3).text())
        self.a_reason.setText(self.appointments_table.item(row, 4).text())
        self.a_status.setCurrentText(self.appointments_table.item(row, 5).text())

    def clear_appointment_form(self):
        self.selected_appointment_id = None
        self.a_patient_id.setValue(1)
        self.a_staff_id.setValue(1)
        self.a_date.clear()
        self.a_reason.clear()
        self.a_status.setCurrentIndex(0)

    def handle_update_appointment(self):
        if self.selected_appointment_id is None:
            QMessageBox.warning(self, "No Selection", "Click an appointment row first.")
            return
        try:
            appointment = Appointment(
                appointment_id=self.selected_appointment_id,
                patient_id=self.a_patient_id.value(),
                staff_id=self.a_staff_id.value(),
                appointment_date=datetime.fromisoformat(self.a_date.text().strip()),
                reason=self.a_reason.text(),
                status=self.a_status.currentText(),
            )
            self.db.update_appointment(appointment)
            self.registry.update_record(self.selected_appointment_id, appointment)
            self.clear_appointment_form()
            self.load_appointments()
            self._refresh_dashboard_after_write()
            QMessageBox.information(self, "Updated", "Appointment record updated.")
        except Exception as exc:
            QMessageBox.warning(self, "Update Error", str(exc))

    def handle_delete_appointment(self):
        if self.selected_appointment_id is None:
            QMessageBox.warning(self, "No Selection", "Click an appointment row first.")
            return
        confirm = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Delete Appointment #{self.selected_appointment_id}?",
        )
        if confirm == QMessageBox.StandardButton.Yes:
            try:
                self.db.delete_appointment(self.selected_appointment_id)
                self.registry.delete_record(self.selected_appointment_id, Appointment)
                self.clear_appointment_form()
                self.load_appointments()
                self._refresh_dashboard_after_write()
                QMessageBox.information(self, "Deleted", "Appointment record removed.")
            except Exception as exc:
                QMessageBox.warning(self, "Delete Error", str(exc))

    def load_appointments(self):
        appts = self.db.get_all_appointments()
        records = []
        for a in appts:
            records.append(
                [
                    str(a.entity_id),
                    str(a.patient_id),
                    str(a.staff_id),
                    str(a.appointment_date),
                    a.reason,
                    a.status,
                ]
            )
        self._set_table_records(self.appointments_table, records)

    # =========================================================
    # TAB 3: MEDICINES
    # =========================================================
    def _build_medicines_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)

        form_group = QGroupBox("Medicine details")
        form_layout = QGridLayout(form_group)
        form_layout.setHorizontalSpacing(14)
        form_layout.setVerticalSpacing(8)
        self.m_name = QLineEdit()
        self.m_category = QLineEdit()
        self.m_strength = QLineEdit()
        self.m_strength.setPlaceholderText("e.g. 500 mg")
        self.m_form = QLineEdit()
        self.m_form.setPlaceholderText("e.g. Tablet, Capsule, Syrup")
        self.m_reorder = QSpinBox()
        self.m_reorder.setMinimum(0)
        self.m_reorder.setMaximum(10000)
        self.m_reorder.setValue(10)
        self.m_desc = QLineEdit()

        form_layout.addWidget(QLabel("Medicine name *"), 0, 0)
        form_layout.addWidget(self.m_name, 0, 1)
        form_layout.addWidget(QLabel("Strength"), 0, 2)
        form_layout.addWidget(self.m_strength, 0, 3)
        form_layout.addWidget(QLabel("Reorder level *"), 0, 4)
        form_layout.addWidget(self.m_reorder, 0, 5)
        form_layout.addWidget(QLabel("Category"), 1, 0)
        form_layout.addWidget(self.m_category, 1, 1)
        form_layout.addWidget(QLabel("Dosage form *"), 1, 2)
        form_layout.addWidget(self.m_form, 1, 3)
        form_layout.addWidget(QLabel("Description"), 1, 4)
        form_layout.addWidget(self.m_desc, 1, 5)
        for column in (1, 3, 5):
            form_layout.setColumnStretch(column, 1)
        layout.addWidget(form_group)

        medicine_buttons = QHBoxLayout()
        btn_add = QPushButton("Add Medicine")
        btn_add.setObjectName("primaryButton")
        btn_add.clicked.connect(self.handle_add_medicine)
        btn_update = QPushButton("Update Medicine")
        btn_update.clicked.connect(self.handle_update_medicine)
        btn_delete = QPushButton("Delete Medicine")
        btn_delete.setObjectName("dangerButton")
        btn_delete.clicked.connect(self.handle_delete_medicine)
        btn_clear = QPushButton("Clear")
        btn_clear.clicked.connect(self.clear_medicine_form)
        medicine_buttons.addWidget(btn_add)
        medicine_buttons.addWidget(btn_update)
        medicine_buttons.addWidget(btn_delete)
        medicine_buttons.addWidget(btn_clear)
        layout.addLayout(medicine_buttons)

        self.medicines_table = QTableWidget()
        self._configure_data_table(self.medicines_table)
        self.medicines_table.setColumnCount(7)
        self.medicines_table.setHorizontalHeaderLabels(
            [
                "ID",
                "Medicine Name",
                "Category",
                "Strength",
                "Dosage Form",
                "Reorder Level",
                "Description",
            ]
        )
        for column, width in enumerate((72, 190, 145, 110, 145, 125, 260)):
            self.medicines_table.setColumnWidth(column, width)
        self.medicines_table.cellClicked.connect(self.on_medicine_row_clicked)
        self.medicines_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Interactive
        )
        self.medicines_table.setMinimumHeight(210)
        self.medicines_table.horizontalHeader().setStretchLastSection(True)
        self._add_table_heading(
            layout,
            "Medicine catalogue",
            "Browse medicine details and stock reorder thresholds.",
            self.medicines_table,
            "Search medicines by name, category or form...",
            self.load_medicines,
        )
        layout.addWidget(self.medicines_table, 1)

        self.tabs.addTab(tab, "Medicines")

    def handle_add_medicine(self):
        try:
            med = Medicine(
                medicine_name=self.m_name.text(),
                category=self.m_category.text(),
                strength=self.m_strength.text(),
                dosage_form=self.m_form.text(),
                reorder_level=self.m_reorder.value(),
                description=self.m_desc.text(),
            )
            self.db.add_medicine(med)
            self.clear_medicine_form()
            self.table_searches[self.medicines_table].clear()
            self.load_medicines()
            self._refresh_dashboard_after_write()
            self.db.sync_sequence("medicines", "medicine_id")
            self._show_last_table_page(self.medicines_table)
            QMessageBox.information(self, "Success", med.get_summary())
        except Exception as exc:
            QMessageBox.warning(self, "Medicine Error", str(exc))

    def on_medicine_row_clicked(self, row: int, _col: int):
        self.selected_medicine_id = int(
            self.medicines_table.item(row, 0).text()
        )
        self.m_name.setText(self.medicines_table.item(row, 1).text())
        self.m_category.setText(self.medicines_table.item(row, 2).text())
        self.m_strength.setText(self.medicines_table.item(row, 3).text())
        self.m_form.setText(self.medicines_table.item(row, 4).text())
        self.m_reorder.setValue(int(self.medicines_table.item(row, 5).text()))
        self.m_desc.setText(self.medicines_table.item(row, 6).text())

    def clear_medicine_form(self):
        self.selected_medicine_id = None
        for field in (self.m_name, self.m_category, self.m_strength, self.m_form, self.m_desc):
            field.clear()
        self.m_reorder.setValue(10)

    def handle_update_medicine(self):
        if self.selected_medicine_id is None:
            QMessageBox.warning(self, "No Selection", "Click a medicine row first.")
            return
        try:
            med = Medicine(
                medicine_id=self.selected_medicine_id,
                medicine_name=self.m_name.text(),
                category=self.m_category.text(),
                strength=self.m_strength.text(),
                dosage_form=self.m_form.text(),
                reorder_level=self.m_reorder.value(),
                description=self.m_desc.text(),
            )
            self.db.update_medicine(med)
            self.registry.update_record(self.selected_medicine_id, med)
            self.clear_medicine_form()
            self.load_medicines()
            self._refresh_dashboard_after_write()
            QMessageBox.information(self, "Updated", "Medicine record updated.")
        except Exception as exc:
            QMessageBox.warning(self, "Update Error", str(exc))

    def handle_delete_medicine(self):
        if self.selected_medicine_id is None:
            QMessageBox.warning(self, "No Selection", "Click a medicine row first.")
            return
        confirm = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Delete Medicine #{self.selected_medicine_id}?",
        )
        if confirm == QMessageBox.StandardButton.Yes:
            try:
                self.db.delete_medicine(self.selected_medicine_id)
                self.registry.delete_record(self.selected_medicine_id, Medicine)
                self.clear_medicine_form()
                self.load_medicines()
                self._refresh_dashboard_after_write()
                QMessageBox.information(self, "Deleted", "Medicine record removed.")
            except Exception as exc:
                QMessageBox.warning(self, "Delete Error", str(exc))

    def load_medicines(self):
        meds = self.db.get_all_medicines()
        records = [
            [
                str(m.entity_id),
                m.medicine_name,
                m.category,
                m.strength,
                m.dosage_form,
                str(m.reorder_level),
                m.description,
            ]
            for m in meds
        ]
        self._set_table_records(self.medicines_table, records)

    def load_all_data(self):
        self.load_patients()
        self.load_appointments()
        self.load_medicines()
        errors = self.refresh_dashboard_summary()
        if errors:
            QMessageBox.warning(
                self,
                "Dashboard Summary Error",
                "Some table totals could not be loaded:\n" + "\n".join(errors),
            )

    def refresh_all_data(self, reveal_table: QTableWidget | None = None):
        loaders = [
            ("Patients", self.load_patients),
            ("Appointments", self.load_appointments),
            ("Medicines", self.load_medicines),
        ]
        loaders.extend(
            (
                f"{schema_name}.{table_name}",
                lambda schema_name=schema_name, table_name=table_name, table=table:
                    self._load_database_table(schema_name, table_name, table),
            )
            for (schema_name, table_name), table in self.database_table_widgets.items()
        )

        errors = []
        for label, loader in loaders:
            try:
                loader()
            except Exception as exc:
                errors.append(f"{label}: {exc}")

        errors.extend(self.refresh_dashboard_summary())
        if reveal_table is not None:
            self._show_last_table_page(reveal_table)

        if errors:
            QMessageBox.warning(
                self,
                "Refresh Error",
                "Some records could not be refreshed:\n" + "\n".join(errors),
            )

    def _set_table_records(self, table: QTableWidget, records: list[list[str]]):
        if records and records[0]:
            try:
                numeric_ids = [int(record[0]) for record in records]
                if len(numeric_ids) == len(records):
                    records = [
                        record
                        for _, record in sorted(
                            zip(numeric_ids, records),
                            key=lambda item: item[0],
                        )
                    ]
            except (TypeError, ValueError):
                pass
        self.table_records[table] = records
        self.table_page_indices.setdefault(table, 0)
        self._render_table_page(table)

    def _matching_table_records(
        self, table: QTableWidget, query: str | None = None
    ) -> list[list[str]]:
        search = self.table_searches.get(table)
        if query is None:
            query = search.text() if search is not None else ""
        query = query.strip().casefold()
        records = self.table_records.get(table, [])
        if not query:
            return records
        return [
            record
            for record in records
            if query in " ".join(record).casefold()
        ]

    def _render_table_page(self, table: QTableWidget, query: str | None = None):
        records = self._matching_table_records(table, query)
        page_count = max(1, (len(records) + self.PAGE_SIZE - 1) // self.PAGE_SIZE)
        page_index = min(
            max(self.table_page_indices.get(table, 0), 0), page_count - 1
        )
        self.table_page_indices[table] = page_index
        start = page_index * self.PAGE_SIZE
        page_records = records[start : start + self.PAGE_SIZE]

        table.setRowCount(len(page_records))
        for row_index, record in enumerate(page_records):
            for column_index, value in enumerate(record):
                table.setItem(
                    row_index, column_index, QTableWidgetItem(value)
                )

        previous, page_label, next_button = self.table_page_controls[table]
        previous.setEnabled(page_index > 0)
        next_button.setEnabled(page_index + 1 < page_count)
        if records:
            page_label.setText(
                f"{start + 1}-{start + len(page_records)} of {len(records)} "
                f"(Page {page_index + 1}/{page_count})"
            )
        else:
            page_label.setText("0 records (Page 1/1)")

    def _show_last_table_page(self, table: QTableWidget):
        records = self._matching_table_records(table)
        self.table_page_indices[table] = max(
            0, (len(records) - 1) // self.PAGE_SIZE
        )
        self._render_table_page(table)

    def _search_table(self, table: QTableWidget, query: str):
        self.table_page_indices[table] = 0
        self._render_table_page(table, query)

    def _change_table_page(self, table: QTableWidget, offset: int):
        self.table_page_indices[table] = self.table_page_indices.get(table, 0) + offset
        self._render_table_page(table)

    @staticmethod
    def _configure_data_table(table_widget: QTableWidget):
        table_widget.setAlternatingRowColors(True)
        table_widget.setShowGrid(False)
        table_widget.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        table_widget.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        table_widget.setWordWrap(False)
        table_widget.verticalHeader().setVisible(False)
        table_widget.verticalHeader().setDefaultSectionSize(38)
        table_widget.horizontalHeader().setHighlightSections(False)

    def _add_table_heading(
        self,
        layout: QVBoxLayout,
        title: str,
        subtitle: str,
        table: QTableWidget,
        placeholder: str,
        refresh_callback=None,
    ):
        heading = QHBoxLayout()
        title_layout = QVBoxLayout()
        title_label = QLabel(title)
        title_label.setObjectName("sectionTitle")
        subtitle_label = QLabel(subtitle)
        subtitle_label.setObjectName("sectionSubtitle")
        title_layout.addWidget(title_label)
        title_layout.addWidget(subtitle_label)
        heading.addLayout(title_layout)
        heading.addStretch()
        search = QLineEdit()
        search.setObjectName("tableSearch")
        search.setPlaceholderText(placeholder)
        search.setClearButtonEnabled(True)
        search.textChanged.connect(
            lambda text, current_table=table: self._search_table(current_table, text)
        )
        heading.addWidget(search)
        self.table_searches[table] = search
        previous = QPushButton("Previous")
        previous.setEnabled(False)
        previous.clicked.connect(
            lambda: self._change_table_page(table, -1)
        )
        page_label = QLabel("0 records (Page 1/1)")
        next_button = QPushButton("Next")
        next_button.setEnabled(False)
        next_button.clicked.connect(lambda: self._change_table_page(table, 1))
        heading.addWidget(previous)
        heading.addWidget(page_label)
        heading.addWidget(next_button)
        self.table_page_controls[table] = (previous, page_label, next_button)
        refresh = QPushButton("Refresh")
        refresh.clicked.connect(lambda: self._refresh_page(refresh_callback))
        heading.addWidget(refresh)
        layout.addLayout(heading)

    def _refresh_page(self, callback):
        if callback is None:
            self.refresh_all_data()
            return
        try:
            callback()
            errors = self.refresh_dashboard_summary()
            if errors:
                QMessageBox.warning(
                    self,
                    "Dashboard Summary Error",
                    "Some table totals could not be refreshed:\n"
                    + "\n".join(errors),
                )
        except Exception as exc:
            QMessageBox.warning(self, "Refresh Error", str(exc))

    def _build_database_table_tabs(self):
        managed_tables = {
            ("public", "patients"),
            ("public", "appointments"),
            ("public", "medicines"),
        }
        for schema_name, table_name in self.database_tables:
            if (schema_name, table_name) in managed_tables:
                continue

            tab = QWidget()
            layout = QVBoxLayout(tab)
            table_widget = QTableWidget()
            self._configure_data_table(table_widget)
            table_widget.horizontalHeader().setSectionResizeMode(
                QHeaderView.ResizeMode.Stretch
            )
            self.database_table_widgets[(schema_name, table_name)] = table_widget
            self._add_table_heading(
                layout,
                table_name.replace("_", " ").title(),
                f"Read-only records from {schema_name}.{table_name}.",
                table_widget,
                f"Search {table_name} records...",
                lambda schema_name=schema_name, table_name=table_name, table=table_widget:
                    self._load_database_table(schema_name, table_name, table),
            )

            layout.addWidget(table_widget)
            try:
                self._load_database_table(schema_name, table_name, table_widget)
            except Exception as exc:
                error_label = QLabel(
                    f"Could not load {schema_name}.{table_name}:\n{exc}"
                )
                self.database_table_errors[(schema_name, table_name)] = error_label
                layout.addWidget(error_label)
            if table_name == "users":
                privacy_note = QLabel("Password hashes are hidden.")
                privacy_note.setObjectName("privacyNote")
                layout.addWidget(privacy_note)

            tab_name = table_name.replace("_", " ").title()
            if schema_name != "public":
                tab_name = f"{schema_name}.{tab_name}"
            self.tabs.addTab(tab, tab_name)
            self.tabs.setTabToolTip(
                self.tabs.count() - 1, f"Read-only view of {schema_name}.{table_name}"
            )

    def _load_database_table(
        self, schema_name: str, table_name: str, table_widget: QTableWidget
    ):
        columns, rows = self.db.get_table_data(schema_name, table_name)
        table_widget.setColumnCount(len(columns))
        table_widget.setHorizontalHeaderLabels(columns)
        records = [
            ["" if value is None else str(value) for value in row]
            for row in rows
        ]
        self._set_table_records(table_widget, records)
        error_label = self.database_table_errors.pop((schema_name, table_name), None)
        if error_label is not None:
            error_label.hide()
            error_label.deleteLater()

    def closeEvent(self, event):
        self.db.close()
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Electronic Health Records Management System")
    app.setApplicationDisplayName("Electronic Health Records Management System")
    window = PRMSMainWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
