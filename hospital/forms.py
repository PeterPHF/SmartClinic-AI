from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.utils import timezone

from .models import Appointment, Department, Doctor, Patient

class LoginForm(forms.ModelForm):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)
    class Meta:
        model = Patient
        fields = ['username', 'password']
        
class PatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ['name', 'date_of_birth', 'phone']
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
        }

class PatientUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ['username', 'email', 'password1', 'password2']


class DoctorUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ['username', 'email', 'password1', 'password2']

    def clean_email(self):
        email = self.cleaned_data['email']

        if not Doctor.objects.filter(email=email).exists():
            raise forms.ValidationError("No doctor profile was found for this email. Please contact the admin.")

        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("An account with this doctor email already exists.")

        return email


class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['doctor', 'date_time', 'reason']
        widgets = {
            'date_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'reason': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['doctor'].queryset = Doctor.objects.select_related('department').order_by('name')

    def clean_date_time(self):
        date_time = self.cleaned_data['date_time']
        if date_time is None:
            return date_time

        if date_time <= timezone.now():
            raise forms.ValidationError("Please choose an appointment time in the future.")
        return date_time

    def clean(self):
        cleaned_data = super().clean()
        doctor = cleaned_data.get('doctor')
        date_time = cleaned_data.get('date_time')

        if doctor and date_time:
            doctor_conflict = Appointment.objects.filter(
                doctor=doctor,
                date_time=date_time,
                status='scheduled',
            ).exists()
            if doctor_conflict:
                self.add_error('date_time', "This doctor already has a scheduled appointment at that time.")

        return cleaned_data


class DepartmentForm(forms.ModelForm):
    class Meta:
        model = Department
        fields = ['name', 'description']
        widgets = {
            'description': forms.Textarea(attrs={'rows': 3}),
        }


class DoctorForm(forms.ModelForm):
    username = forms.CharField(max_length=150)
    password1 = forms.CharField(widget=forms.PasswordInput)
    password2 = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = Doctor
        fields = ['name', 'speciality', 'email', 'department']

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['department'].queryset = Department.objects.order_by('name')

    def clean_username(self):
        username = self.cleaned_data['username']
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("This username is already in use.")
        return username

    def clean_email(self):
        email = self.cleaned_data['email']
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError("This email is already linked to another account.")
        if Doctor.objects.filter(email=email).exists():
            raise forms.ValidationError("A doctor profile with this email already exists.")
        return email

    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')

        if password1 and password2 and password1 != password2:
            self.add_error('password2', "Passwords do not match.")

        return cleaned_data

    def save(self, commit=True):
        doctor = super().save(commit=False)
        user = User.objects.create_user(
            username=self.cleaned_data['username'],
            email=self.cleaned_data['email'],
            password=self.cleaned_data['password1'],
        )
        if commit:
            doctor.save()
        return doctor


class AdminPatientForm(forms.ModelForm):
    class Meta:
        model = Patient
        fields = ['name', 'date_of_birth', 'phone']
        widgets = {
            'date_of_birth': forms.DateInput(attrs={'type': 'date'}),
        }


class AdminAppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['patient', 'doctor', 'date_time', 'status', 'reason']
        widgets = {
            'date_time': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'reason': forms.Textarea(attrs={'rows': 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['patient'].queryset = Patient.objects.order_by('name')
        self.fields['doctor'].queryset = Doctor.objects.select_related('department').order_by('name')

    def clean_date_time(self):
        date_time = self.cleaned_data['date_time']
        if date_time is None:
            return date_time

        if date_time <= timezone.now():
            raise forms.ValidationError("Please choose an appointment time in the future.")
        return date_time

    def clean(self):
        cleaned_data = super().clean()
        patient = cleaned_data.get('patient')
        doctor = cleaned_data.get('doctor')
        date_time = cleaned_data.get('date_time')

        if patient and date_time:
            patient_conflict = Appointment.objects.filter(
                patient=patient,
                date_time=date_time,
                status='scheduled',
            ).exists()
            if patient_conflict:
                self.add_error('date_time', "This patient already has a scheduled appointment at that time.")

        if doctor and date_time:
            doctor_conflict = Appointment.objects.filter(
                doctor=doctor,
                date_time=date_time,
                status='scheduled',
            ).exists()
            if doctor_conflict:
                self.add_error('date_time', "This doctor already has a scheduled appointment at that time.")

        return cleaned_data
