from django.db import models
from django.db.models import Q
from django.contrib.auth.models import User


# Create your models here.
class Department(models.Model):
    name = models.CharField(max_length=20)
    description = models.TextField(default=None, blank=True, null=True)
    
    def __str__(self):
        return self.name
    
class Doctor(models.Model):
    name = models.CharField(max_length=20)
    speciality = models.CharField(max_length=20)
    email = models.EmailField()
    department = models.ForeignKey(Department, on_delete=models.CASCADE)
    
    def __str__(self):
        return self.name

class Patient(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    name = models.CharField(max_length=20)
    date_of_birth = models.DateField()
    phone = models.CharField(max_length=11)
    
    def __str__(self):
        return self.name

class Appointment(models.Model):
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE)
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE)
    reason = models.TextField(default=None)
    status = models.CharField(max_length=20,
                              choices=[('scheduled', 'Scheduled'),
                                       ('completed', 'Completed'),
                                       ('cancelled', 'Cancelled')])
    date_time = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.doctor.name} - {self.patient.name} - {self.date_time}"
    
class AIPrediction(models.Model):
    appointment_id = models.ForeignKey(Appointment, on_delete=models.CASCADE)
    predicted_diagnosis = models.TextField(default=None)
    confidence_score = models.FloatField(default=0.0)
    model_version = models.CharField(max_length=20)
    status = models.CharField(max_length=20,
                              choices=[('SUCCESS', 'Success'),
                                       ('FAILED', 'Failed')])
    error_message = models.TextField(default=None, blank=True, null=True)
    latency_ms = models.FloatField(default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)
    token_count = models.IntegerField(default=0)
    
    def __str__(self):
        return f"Prediction {self.predicted_diagnosis}"
