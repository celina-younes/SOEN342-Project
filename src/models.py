from dataclasses import dataclass, field
from datetime import date, datetime, time, timezone
from typing import Optional
import uuid


@dataclass
class HealthcareProfessional:
    first_name: str
    last_name: str
    title: str
    specialty: str
    professional_id: str = field(
        default_factory=lambda: str(uuid.uuid4())
    )

    @property
    def full_name(self) -> str:
        return f"{self.first_name} {self.last_name}"


@dataclass
class Patient:
    full_name: str
    telephone: str
    ramq_no: Optional[str] = None
    has_referral: bool = False
    patient_id: str = field(default_factory=lambda: str(uuid.uuid4()))

8
@dataclass
class Referral:
    patient: Patient
    clinical_reason: str
    priority: str
    status: str = "Pending"
    referring_professional: Optional[HealthcareProfessional] = None
    requested_specialty: Optional[str] = None
    requested_professional: Optional[HealthcareProfessional] = None
    referral_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    referral_type: str = field(kw_only=True)

    def __post_init__(self):
        if not isinstance(self.referral_type, str) or not self.referral_type.strip():
            raise ValueError("A referral type is required.")

        if self.referring_professional is None:
            raise ValueError("A referring professional is required.")

        if (
            self.requested_professional is None
            and not (
                self.requested_specialty
                and self.requested_specialty.strip()
            )
        ):
            raise ValueError(
                "A requested specialty or requested professional is required."
            )


@dataclass
class WaitlistEntry:
    patient: Patient
    preferred_start_date: date
    preferred_end_date: date
    priority: str
    requested_professional: Optional[HealthcareProfessional] = None
    requested_specialty: Optional[str] = None
    entry_status: str = "WAITING"
    offer_status: str = "NOT_OFFERED"
    entry_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    created_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    offered_slot_id: Optional[str] = None
    offered_at: Optional[datetime] = None
    appointment_id: Optional[str] = None

    def __post_init__(self):
        if not isinstance(self.patient, Patient):
            raise ValueError("An existing patient is required.")

        for field_name, value in (
            ("Preferred start date", self.preferred_start_date),
            ("Preferred end date", self.preferred_end_date),
        ):
            if not isinstance(value, date) or isinstance(value, datetime):
                raise ValueError(f"{field_name} must be a date.")

        if self.preferred_start_date > self.preferred_end_date:
            raise ValueError(
                "Preferred start date must be on or before end date."
            )

        if (
            self.requested_professional is not None
            and not isinstance(
                self.requested_professional,
                HealthcareProfessional,
            )
        ):
            raise ValueError("Requested professional is invalid.")

        if self.requested_specialty is not None:
            if not isinstance(self.requested_specialty, str):
                raise ValueError("Requested specialty must be text.")
            self.requested_specialty = self.requested_specialty.strip() or None

        if (
            self.requested_professional is None
            and self.requested_specialty is None
        ):
            raise ValueError(
                "A requested professional or specialty is required."
            )

        self.priority = self.normalize_priority(self.priority)
        if not isinstance(self.entry_status, str):
            raise ValueError("Waiting-list entry status is invalid.")
        if not isinstance(self.offer_status, str):
            raise ValueError("Appointment-offer status is invalid.")
        self.entry_status = self.entry_status.upper()
        self.offer_status = self.offer_status.upper()

        if self.entry_status not in (
            "WAITING",
            "OFFERED",
            "ACCEPTED",
            "DECLINED",
        ):
            raise ValueError("Invalid waiting-list entry status.")

        if self.offer_status not in (
            "NOT_OFFERED",
            "OFFERED",
            "ACCEPTED",
            "DECLINED",
        ):
            raise ValueError("Invalid appointment-offer status.")

        if self.entry_status == "OFFERED" and (
            self.offer_status != "OFFERED"
            or self.offered_slot_id is None
            or self.offered_at is None
        ):
            raise ValueError("An offered entry must identify its offer.")

        if self.entry_status == "WAITING" and (
            self.offer_status != "NOT_OFFERED"
            or self.offered_slot_id is not None
            or self.offered_at is not None
            or self.appointment_id is not None
        ):
            raise ValueError("A waiting entry cannot have an appointment offer.")

        if self.entry_status == "ACCEPTED" and (
            self.offer_status != "ACCEPTED"
            or self.appointment_id is None
            or self.offered_slot_id is None
            or self.offered_at is None
        ):
            raise ValueError("An accepted entry must identify its appointment.")

        if self.entry_status == "DECLINED" and (
            self.offer_status != "DECLINED"
            or self.offered_slot_id is None
            or self.offered_at is None
            or self.appointment_id is not None
        ):
            raise ValueError("A declined entry must identify its offer.")

        if not isinstance(self.created_at, datetime):
            raise ValueError("Entry creation time must be a datetime.")
        if self.created_at.tzinfo is None:
            self.created_at = self.created_at.replace(tzinfo=timezone.utc)
        else:
            self.created_at = self.created_at.astimezone(timezone.utc)

        if self.offered_at is not None:
            if not isinstance(self.offered_at, datetime):
                raise ValueError("Offer time must be a datetime.")
            if self.offered_at.tzinfo is None:
                self.offered_at = self.offered_at.replace(
                    tzinfo=timezone.utc
                )
            else:
                self.offered_at = self.offered_at.astimezone(timezone.utc)

    @staticmethod
    def normalize_priority(priority: str) -> str:
        if not isinstance(priority, str):
            raise ValueError("Priority must be High, Medium, or Low.")

        normalized = priority.strip().casefold()
        priorities = {
            "high": "High",
            "medium": "Medium",
            "low": "Low",
        }
        if normalized not in priorities:
            raise ValueError("Priority must be High, Medium, or Low.")
        return priorities[normalized]


@dataclass
class AvailabilitySlot:
    professional: HealthcareProfessional
    slot_date: date
    start_time: time
    end_time: time
    is_booked: bool = False
    slot_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])

    def overlaps(self, other: "AvailabilitySlot") -> bool:
        return (
            self.slot_date == other.slot_date
            and self.start_time < other.end_time
            and other.start_time < self.end_time
        )

    def __str__(self) -> str:
        status = "BOOKED" if self.is_booked else "AVAILABLE"
        return (
            f"[{self.slot_id}] {self.slot_date} | "
            f"{self.start_time.strftime('%H:%M')}-{self.end_time.strftime('%H:%M')} | "
            f"{self.professional.title} {self.professional.full_name} "
            f"({self.professional.specialty}) [{status}]"
        )

@dataclass
class Resource:
    name: str
    resource_type: str
    resource_id: str = field(
        default_factory=lambda: str(uuid.uuid4())
    )
    
@dataclass
class Appointment:
    patient: Patient
    slot: AvailabilitySlot
    booking_channel: str  # "WALK-IN" or "PHONE"
    appointment_id: str = field(default_factory=lambda: str(uuid.uuid4())[:8])
    appointment_status: str = "Confirmed"
    additional_notes: str = ""
    resources: list[Resource] = field(default_factory=list)
    referral_type: Optional[str] = None

    def close(self, additional_notes: str = ""):
            if self.appointment_status == "Completed":
                raise ValueError("Appointment is already closed.")

            if self.appointment_status == "Cancelled":
                raise ValueError("Cannot close a cancelled appointment.")

            self.additional_notes = additional_notes.strip()
            self.appointment_status = "Completed"
            
    def __str__(self) -> str:
        return (
            f"Appt #{self.appointment_id} ({self.booking_channel}) -> "
            f"Patient: {self.patient.full_name} ({self.patient.telephone}) | "
            f"Prof: {self.slot.professional.full_name} on {self.slot.slot_date} "
            f"at {self.slot.start_time.strftime('%H:%M')}"
        )
