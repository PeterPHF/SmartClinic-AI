from datetime import timedelta

from django.test import TestCase
from django.utils import timezone

from .forms import AdminAppointmentForm, AppointmentForm
from .models import Appointment, Department, Doctor, Patient


class AppointmentModelTests(TestCase):
    def setUp(self):
        self.department = Department.objects.create(name="Cardiology")
        self.doctor = Doctor.objects.create(
            name="Sarah Ahmed",
            speciality="Cardiology",
            email="sarah@example.com",
            department=self.department,
        )
        self.patient = Patient.objects.create(
            name="Omar Ali",
            date_of_birth="1999-01-01",
            phone="01012345678",
        )

    def test_appointment_string_uses_datetime_field(self):
        appointment = Appointment.objects.create(
            doctor=self.doctor,
            patient=self.patient,
            reason="Regular checkup",
            status="scheduled",
            date_time=timezone.now() + timedelta(days=1),
        )

        self.assertIn(str(appointment.date_time), str(appointment))


class AppointmentFormTests(TestCase):
    def setUp(self):
        self.department = Department.objects.create(name="Dermatology")
        self.doctor = Doctor.objects.create(
            name="Mona Adel",
            speciality="Dermatology",
            email="mona@example.com",
            department=self.department,
        )
        self.patient = Patient.objects.create(
            name="Hana Mostafa",
            date_of_birth="2000-05-05",
            phone="01098765432",
        )
        self.other_patient = Patient.objects.create(
            name="Kareem Samir",
            date_of_birth="2001-06-06",
            phone="01011223344",
        )

    def test_patient_appointment_form_rejects_past_time(self):
        form = AppointmentForm(
            data={
                "doctor": self.doctor.id,
                "date_time": (timezone.now() - timedelta(hours=1)).strftime("%Y-%m-%dT%H:%M"),
                "reason": "Skin rash",
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("date_time", form.errors)

    def test_patient_appointment_form_rejects_doctor_conflict(self):
        slot = (timezone.now() + timedelta(days=1)).replace(second=0, microsecond=0)
        Appointment.objects.create(
            doctor=self.doctor,
            patient=self.patient,
            reason="Follow-up",
            status="scheduled",
            date_time=slot,
        )

        form = AppointmentForm(
            data={
                "doctor": self.doctor.id,
                "date_time": slot.strftime("%Y-%m-%dT%H:%M"),
                "reason": "New consultation",
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("date_time", form.errors)

    def test_admin_appointment_form_rejects_patient_conflict(self):
        slot = (timezone.now() + timedelta(days=2)).replace(second=0, microsecond=0)
        Appointment.objects.create(
            doctor=self.doctor,
            patient=self.patient,
            reason="Initial consultation",
            status="scheduled",
            date_time=slot,
        )

        form = AdminAppointmentForm(
            data={
                "patient": self.patient.id,
                "doctor": self.doctor.id,
                "date_time": slot.strftime("%Y-%m-%dT%H:%M"),
                "status": "scheduled",
                "reason": "Second booking",
            }
        )

        self.assertFalse(form.is_valid())
        self.assertIn("date_time", form.errors)
