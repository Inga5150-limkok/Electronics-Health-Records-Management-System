from abc import ABC, abstractmethod
from datetime import date, datetime


class RecordEntity(ABC):
    """Abstract Base Class (Interface) for all PRMS domain entities."""

    def __init__(self, entity_id: int | None = None):
        self.__entity_id = entity_id

    @property
    def entity_id(self) -> int | None:
        return self.__entity_id

    @entity_id.setter
    def entity_id(self, value: int | None):
        if value is not None and value <= 0:
            raise ValueError("Entity ID must be a positive integer.")
        self.__entity_id = value

    @abstractmethod
    def get_summary(self) -> str:
        pass

    @abstractmethod
    def to_dict(self) -> dict:
        pass


class Person(RecordEntity):
    """Base class representing a person in the hospital (Hierarchical Inheritance root)."""

    def __init__(
        self,
        first_name: str,
        last_name: str,
        phone: str = "",
        entity_id: int | None = None,
    ):
        super().__init__(entity_id)
        self.first_name = first_name
        self.last_name = last_name
        self.phone = phone

    @property
    def first_name(self) -> str:
        return self.__first_name

    @first_name.setter
    def first_name(self, value: str):
        if not value or not value.strip():
            raise ValueError("First name cannot be empty.")
        self.__first_name = value.strip()

    @property
    def last_name(self) -> str:
        return self.__last_name

    @last_name.setter
    def last_name(self, value: str):
        if not value or not value.strip():
            raise ValueError("Last name cannot be empty.")
        self.__last_name = value.strip()

    @property
    def phone(self) -> str:
        return self.__phone

    @phone.setter
    def phone(self, value: str):
        cleaned = (value or "").strip()
        if cleaned and not self.is_valid_phone(cleaned):
            raise ValueError("Phone number must contain 7 to 15 digits.")
        self.__phone = cleaned

    @property
    def full_name(self) -> str:
        return f"{self.__first_name} {self.__last_name}"

    @staticmethod
    def is_valid_phone(phone: str) -> bool:
        digits = [ch for ch in phone if ch.isdigit()]
        return 7 <= len(digits) <= 15

    def validate(self) -> bool:
        return bool(self.__first_name and self.__last_name)

    def get_summary(self) -> str:
        return f"Person: {self.full_name} ({self.phone or 'No phone'})"

    def to_dict(self) -> dict:
        return {
            "id": self.entity_id,
            "first_name": self.first_name,
            "last_name": self.last_name,
            "phone": self.phone,
        }


class AuditableMixin:
    """Optional audit behavior for domain entities (multiple inheritance example)."""

    def get_audit_summary(self) -> str:
        return f"{self.__class__.__name__} #{getattr(self, 'entity_id', None) or 'NEW'}"


class Patient(AuditableMixin, Person):
    """Represents a row in the 'patients' table."""

    VALID_GENDERS: tuple[str, ...] = (
        "Male",
        "Female",
        "Other",
        "Prefer not to say",
    )

    def __init__(
        self,
        first_name: str,
        last_name: str,
        date_of_birth: date | str,
        gender: str,
        phone: str = "",
        address: str = "",
        emergency_contact_name: str = "",
        emergency_contact_phone: str = "",
        registration_date: date | None = None,
        patient_id: int | None = None,
    ):
        super().__init__(first_name, last_name, phone, entity_id=patient_id)
        self.date_of_birth = date_of_birth
        self.gender = gender
        self.address = address or ""
        self.emergency_contact_name = emergency_contact_name or ""
        self.emergency_contact_phone = emergency_contact_phone or ""
        self.registration_date = registration_date or date.today()

    @property
    def date_of_birth(self) -> date:
        return self.__date_of_birth

    @date_of_birth.setter
    def date_of_birth(self, value: date | str):
        if isinstance(value, str):
            parsed = date.fromisoformat(value)
        elif isinstance(value, date):
            parsed = value
        else:
            raise ValueError("Invalid date_of_birth format. Use YYYY-MM-DD.")
        if parsed > date.today():
            raise ValueError("Date of birth cannot be in the future.")
        self.__date_of_birth = parsed

    @property
    def gender(self) -> str:
        return self.__gender

    @gender.setter
    def gender(self, value: str):
        if value not in self.VALID_GENDERS:
            raise ValueError(f"Gender must be one of {self.VALID_GENDERS}.")
        self.__gender = value

    def calculate_age(self) -> int:
        today = date.today()
        dob = self.__date_of_birth
        return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))

    def get_summary(self) -> str:
        return (
            f"Patient #{self.entity_id or 'NEW'}: {self.full_name} "
            f"({self.gender}, {self.calculate_age()} yrs)"
        )

    @classmethod
    def from_db_row(cls, row: tuple) -> "Patient":
        pid, fname, lname, dob, gender, phone, addr, ec_name, ec_phone, reg_date = row
        return cls(
            patient_id=pid,
            first_name=fname,
            last_name=lname,
            date_of_birth=dob,
            gender=gender,
            phone=phone or "",
            address=addr or "",
            emergency_contact_name=ec_name or "",
            emergency_contact_phone=ec_phone or "",
            registration_date=reg_date,
        )

    def to_dict(self) -> dict:
        data = super().to_dict()
        data.update(
            {
                "date_of_birth": self.date_of_birth.isoformat(),
                "gender": self.gender,
                "address": self.address,
                "emergency_contact_name": self.emergency_contact_name,
                "emergency_contact_phone": self.emergency_contact_phone,
                "registration_date": str(self.registration_date),
            }
        )
        return data


class StaffMember(Person):
    """Represents a row in the 'staff' table."""

    def __init__(
        self,
        department_id: int,
        first_name: str,
        last_name: str,
        job_title: str,
        phone: str = "",
        email: str = "",
        staff_id: int | None = None,
    ):
        super().__init__(first_name, last_name, phone, entity_id=staff_id)
        self.department_id = department_id
        self.job_title = job_title
        self.email = email

    @property
    def job_title(self) -> str:
        return self.__job_title

    @job_title.setter
    def job_title(self, value: str):
        if not value or not value.strip():
            raise ValueError("Job title cannot be empty.")
        self.__job_title = value.strip()

    def get_summary(self) -> str:
        return f"Staff #{self.entity_id or 'NEW'}: {self.full_name} - {self.job_title}"

    @classmethod
    def from_db_row(cls, row: tuple) -> "StaffMember":
        sid, dept_id, fname, lname, title, phone, email = row
        return cls(
            staff_id=sid,
            department_id=dept_id,
            first_name=fname,
            last_name=lname,
            job_title=title,
            phone=phone or "",
            email=email or "",
        )


class SystemUser(StaffMember):
    """Multilevel Inheritance: RecordEntity -> Person -> StaffMember -> SystemUser."""

    VALID_ROLES: tuple[str, ...] = (
        "Administrator",
        "Receptionist",
        "Medical Staff",
        "Pharmacist",
    )

    def __init__(
        self,
        department_id: int,
        first_name: str,
        last_name: str,
        job_title: str,
        username: str,
        role: str,
        phone: str = "",
        email: str = "",
        staff_id: int | None = None,
        user_id: int | None = None,
    ):
        super().__init__(
            department_id, first_name, last_name, job_title, phone, email, staff_id
        )
        self.user_id = user_id
        self.username = username
        self.role = role

    @property
    def role(self) -> str:
        return self.__role

    @role.setter
    def role(self, value: str):
        if value not in self.VALID_ROLES:
            raise ValueError(f"Role must be one of {self.VALID_ROLES}.")
        self.__role = value

    def get_summary(self) -> str:
        return f"User [{self.username}] ({self.role}) - {self.full_name}"


class Appointment(RecordEntity):
    """Represents a row in the 'appointments' table."""

    VALID_STATUSES: tuple[str, ...] = ("Scheduled", "Completed", "Cancelled")

    def __init__(
        self,
        patient_id: int,
        staff_id: int,
        appointment_date: datetime | str,
        reason: str,
        status: str = "Scheduled",
        appointment_id: int | None = None,
    ):
        super().__init__(appointment_id)
        self.patient_id = patient_id
        self.staff_id = staff_id
        self.appointment_date = appointment_date
        self.reason = reason
        self.status = status

    @property
    def reason(self) -> str:
        return self.__reason

    @reason.setter
    def reason(self, value: str):
        if not value or not value.strip():
            raise ValueError("Appointment reason is required.")
        self.__reason = value.strip()

    @property
    def status(self) -> str:
        return self.__status

    @status.setter
    def status(self, value: str):
        if value not in self.VALID_STATUSES:
            raise ValueError(f"Status must be one of {self.VALID_STATUSES}.")
        self.__status = value

    def validate(self) -> bool:
        return bool(self.patient_id and self.staff_id and self.__reason)

    def get_summary(self) -> str:
        return (
            f"Appointment #{self.entity_id or 'NEW'}: Patient {self.patient_id} "
            f"on {self.appointment_date} [{self.status}]"
        )

    @classmethod
    def from_db_row(cls, row: tuple) -> "Appointment":
        aid, pid, sid, appt_date, reason, status = row
        return cls(
            patient_id=pid,
            staff_id=sid,
            appointment_date=appt_date,
            reason=reason,
            status=status,
            appointment_id=aid,
        )

    def to_dict(self) -> dict:
        return {
            "id": self.entity_id,
            "patient_id": self.patient_id,
            "staff_id": self.staff_id,
            "appointment_date": str(self.appointment_date),
            "reason": self.reason,
            "status": self.status,
        }


class Medicine(RecordEntity):
    """Represents a row in the 'medicines' table."""

    def __init__(
        self,
        medicine_name: str,
        dosage_form: str,
        category: str = "",
        strength: str = "",
        reorder_level: int = 0,
        description: str = "",
        medicine_id: int | None = None,
    ):
        super().__init__(medicine_id)
        if not medicine_name or not medicine_name.strip():
            raise ValueError("Medicine name is required.")
        if not dosage_form or not dosage_form.strip():
            raise ValueError("Dosage form is required.")
        if reorder_level < 0:
            raise ValueError("Reorder level cannot be negative.")
        self.medicine_name = medicine_name.strip()
        self.dosage_form = dosage_form.strip()
        self.category = (category or "").strip()
        self.strength = (strength or "").strip()
        self.reorder_level = reorder_level
        self.description = (description or "").strip()

    def get_summary(self) -> str:
        return f"Medicine #{self.entity_id or 'NEW'}: {self.medicine_name}"

    @classmethod
    def from_db_row(cls, row: tuple) -> "Medicine":
        (
            medicine_id,
            name,
            category,
            strength,
            dosage_form,
            reorder_level,
            description,
        ) = row
        return cls(
            medicine_id=medicine_id,
            medicine_name=name,
            category=category or "",
            strength=strength or "",
            dosage_form=dosage_form,
            reorder_level=reorder_level,
            description=description or "",
        )

    def to_dict(self) -> dict:
        return {
            "id": self.entity_id,
            "medicine_name": self.medicine_name,
            "category": self.category,
            "strength": self.strength,
            "dosage_form": self.dosage_form,
            "reorder_level": self.reorder_level,
            "description": self.description,
        }


class PRMSRegistry:
    """In-memory index of records currently loaded or changed by the GUI."""

    def __init__(self):
        self._records: dict[tuple[type, int], RecordEntity] = {}

    def add_record(self, entity_id: int, record: RecordEntity) -> None:
        self._records[(type(record), entity_id)] = record

    def update_record(self, entity_id: int, record: RecordEntity) -> None:
        self._records[(type(record), entity_id)] = record

    def delete_record(
        self,
        entity_id: int,
        record_type: type[RecordEntity] | None = None,
    ) -> None:
        for key in list(self._records):
            record_class, record_id = key
            if record_id == entity_id and (
                record_type is None or issubclass(record_class, record_type)
            ):
                self._records.pop(key, None)

    def get_records(self, record_type: type[RecordEntity] | None = None) -> list[RecordEntity]:
        if record_type is None:
            return list(self._records.values())
        return [
            record
            for (record_class, _), record in self._records.items()
            if issubclass(record_class, record_type)
        ]

    def display_records(self, record_type: type[RecordEntity] | None = None) -> list[str]:
        return [record.get_summary() for record in self.get_records(record_type)]