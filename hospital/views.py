from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test
from django.conf import settings
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from .forms import (
    AdminAppointmentForm,
    AdminPatientForm,
    AppointmentForm,
    DepartmentForm,
    DoctorForm,
    PatientForm,
    PatientUserCreationForm,
)
from .models import Appointment, Department, Doctor, Patient, AIPrediction
from google import genai
from google.genai import types

client = genai.Client(api_key=settings.GEMINI_API_KEY) if settings.GEMINI_API_KEY else None

def home_view(request):
    if not request.user.is_authenticated:
        return redirect('login')

    if request.user.is_staff:
        return redirect('admin_dashboard')

    if hasattr(request.user, 'patient'):
        return redirect('patient_profile', patient_id=request.user.patient.id)

    doctor = Doctor.objects.filter(email=request.user.email).first()
    if doctor:
        return redirect('doctor_profile', doctor_id=doctor.id)

    messages.error(request, "No profile is linked to this account.")
    return redirect('login')


def login_view(request):
    if request.user.is_authenticated:
        return home_view(request)

    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')
        user = authenticate(request, username=u, password=p)
        
        if user is not None:
            login(request, user)
            if user.is_staff:
                return redirect('admin_dashboard')
            else:
                if hasattr(user, 'patient'):
                    return redirect('patient_profile', patient_id=user.patient.id)
                doctor = Doctor.objects.filter(email=user.email).first()
                if doctor:
                    return redirect('doctor_profile', doctor_id=doctor.id)
                return render(request, 'hospital/login.html', {'error': 'No patient profile is linked to this account.'})
        else:
            return render(request, 'hospital/login.html', {'error': 'Invalid credentials'})
            
    return render(request, 'hospital/login.html')


def register(request):
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('admin_dashboard')
        if hasattr(request.user, 'patient'):
            return redirect('patient_profile', patient_id=request.user.patient.id)
        doctor = Doctor.objects.filter(email=request.user.email).first()
        if doctor:
            return redirect('doctor_profile', doctor_id=doctor.id)

    if request.method == "POST":
        form_patient = PatientForm(request.POST)
        form_user = PatientUserCreationForm(request.POST)

        if form_user.is_valid() and form_patient.is_valid():
            try:
                with transaction.atomic():
                    user = form_user.save()
                    patient = form_patient.save(commit=False)
                    patient.user = user
                    patient.save()

                messages.success(request, "Registration successful. Please log in with your new account.")
                return redirect("login")
            except Exception:
                error = "Something went wrong while creating your account. Please try again."
                return render(
                    request,
                    "hospital/register.html",
                    {"form_patient": form_patient, "form_user": form_user, "error": error},
                )
    else:
        form_patient = PatientForm()
        form_user = PatientUserCreationForm()

    return render(
        request,
        "hospital/register.html",
        {"form_patient": form_patient, "form_user": form_user},
    )


@login_required
def logout_view(request):
    logout(request)
    messages.success(request, "You have been logged out successfully.")
    return redirect('login')


@login_required
def patient_profile(request, patient_id):
    if request.user.is_staff:
        return redirect('admin_dashboard')

    patient = getattr(request.user, 'patient', None)
    if patient is None or patient.id != patient_id:
        messages.error(request, "You do not have permission to view that patient profile.")
        return redirect('login')

    if request.method == 'POST':
        appointment_form = AppointmentForm(request.POST)
        
        if appointment_form.is_valid():
            appointment = appointment_form.save(commit=False)
            appointment.patient = patient
            appointment.status = 'scheduled'
            appointment.save()
            messages.success(request, "Your appointment has been booked successfully.")
            if client is None:
                AIPrediction.objects.create(
                    predicted_diagnosis="",
                    model_version=settings.GEMINI_MODEL,
                    status="FAILED",
                    error_message="Gemini API key is not configured.",
                    latency_ms=0,
                    appointment_id=appointment,
                    token_count=0,
                )
                messages.warning(
                    request,
                    "Appointment booked, but AI diagnosis is unavailable because the API key is not configured.",
                )
            else:
                try:
                    response = client.models.generate_content(
                        model=settings.GEMINI_MODEL,
                        config=types.GenerateContentConfig(
                            system_instruction="You are a helpful hospital assistant that provides preliminary diagnosis for doctors, based on the patient's reason for visit. Provide a concise diagnosis based on the reason provided. return only the diagnosis without any additional text. return a text not a markdown",
                        ),
                        contents=appointment.reason,
                    )
                    predicted_diagnosis = response.text
                
                    AIPrediction.objects.create(
                        predicted_diagnosis=predicted_diagnosis,
                        model_version=settings.GEMINI_MODEL,
                        status="SUCCESS",
                        appointment_id=appointment,
                        token_count=response.usage_metadata.candidates_token_count,
                    )
            
                except Exception as e:
                    AIPrediction.objects.create(
                        predicted_diagnosis="",
                        model_version=settings.GEMINI_MODEL,
                        status="FAILED",
                        error_message=str(e),
                        latency_ms=0,
                        appointment_id=appointment,
                        token_count=0,
                    )
                
                    messages.error(request, f"AI Error: {e}")

            return redirect('patient_profile', patient_id=patient.id)
    else:
        appointment_form = AppointmentForm()

    appointments = Appointment.objects.filter(patient=patient).select_related('doctor').order_by('-date_time')
    return render(
        request,
        'hospital/patient_profile.html',
        {'patient': patient, 'appointments': appointments, 'appointment_form': appointment_form},
    )


@login_required
@user_passes_test(lambda user: user.is_staff, login_url='login')
def admin_dashboard(request):
    department_form = DepartmentForm(prefix='department')
    doctor_form = DoctorForm(prefix='doctor')
    patient_form = AdminPatientForm(prefix='patient')
    appointment_form = AdminAppointmentForm(prefix='appointment')

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'add_department':
            department_form = DepartmentForm(request.POST, prefix='department')
            if department_form.is_valid():
                department_form.save()
                messages.success(request, "Department added successfully.")
                return redirect('admin_dashboard')
            messages.error(request, "Please fix the department form errors.")

        elif action == 'add_doctor':
            doctor_form = DoctorForm(request.POST, prefix='doctor')
            if doctor_form.is_valid():
                try:
                    with transaction.atomic():
                        doctor_form.save()
                    messages.success(request, "Doctor account added successfully.")
                    return redirect('admin_dashboard')
                except Exception:
                    messages.error(request, "Something went wrong while creating the doctor account.")
            messages.error(request, "Please fix the doctor form errors.")

        elif action == 'add_patient':
            patient_form = AdminPatientForm(request.POST, prefix='patient')
            if patient_form.is_valid():
                patient_form.save()
                messages.success(request, "Patient added successfully.")
                return redirect('admin_dashboard')
            messages.error(request, "Please fix the patient form errors.")

        elif action == 'add_appointment':
            appointment_form = AdminAppointmentForm(request.POST, prefix='appointment')
            if appointment_form.is_valid():
                appointment_form.save()
                messages.success(request, "Appointment added successfully.")
                return redirect('admin_dashboard')
            messages.error(request, "Please fix the appointment form errors.")

        else:
            messages.error(request, "Unknown admin action.")

    appointments = Appointment.objects.select_related('doctor', 'patient').order_by('-date_time')[:8]
    recent_patients = Patient.objects.select_related('user').order_by('-id')[:6]
    recent_doctors = Doctor.objects.select_related('department').order_by('-id')[:6]
    departments = Department.objects.order_by('name')[:6]
    context = {
        'appointments': appointments,
        'recent_patients': recent_patients,
        'recent_doctors': recent_doctors,
        'departments': departments,
        'patients_count': Patient.objects.count(),
        'doctors_count': Doctor.objects.count(),
        'appointments_count': Appointment.objects.count(),
        'departments_count': Department.objects.count(),
        'department_form': department_form,
        'doctor_form': doctor_form,
        'patient_form': patient_form,
        'appointment_form': appointment_form,
    }
    return render(request, 'hospital/admin_dashboard.html', context)


@login_required
def doctor_profile(request, doctor_id):
    doctor = get_object_or_404(Doctor.objects.select_related('department'), id=doctor_id)

    if not request.user.is_staff and request.user.email != doctor.email:
        messages.error(request, "You do not have permission to view that doctor profile.")
        if hasattr(request.user, 'patient'):
            return redirect('patient_profile', patient_id=request.user.patient.id)
        return redirect('login')

    if request.method == 'POST':
        appointment_id = request.POST.get('appointment_id')
        new_status = request.POST.get('status')
        appointment = get_object_or_404(Appointment, id=appointment_id, doctor=doctor)

        if new_status in {'completed', 'cancelled'}:
            appointment.status = new_status
            appointment.save(update_fields=['status'])
            messages.success(request, f"Appointment marked as {new_status}.")
            return redirect('doctor_profile', doctor_id=doctor.id)

        messages.error(request, "Invalid appointment status.")

    appointments = list(
        Appointment.objects.filter(doctor=doctor)
        .select_related('patient')
        .prefetch_related('aiprediction_set')
        .order_by('-date_time')
    )
    for appointment in appointments:
        predictions = sorted(
            appointment.aiprediction_set.all(),
            key=lambda prediction: prediction.created_at,
            reverse=True,
        )
        appointment.latest_prediction = predictions[0] if predictions else None

    status_counts = {
        'scheduled': sum(1 for appointment in appointments if appointment.status == 'scheduled'),
        'completed': sum(1 for appointment in appointments if appointment.status == 'completed'),
        'cancelled': sum(1 for appointment in appointments if appointment.status == 'cancelled'),
    }
    return render(
        request,
        'hospital/doctor_profile.html',
        {'doctor': doctor, 'appointments': appointments, 'status_counts': status_counts},
    )
