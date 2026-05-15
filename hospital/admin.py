from django.contrib import admin
from .models import Appointment, Department, Doctor, Patient, AIPrediction
# Register your models here.
admin.site.register(Department)
admin.site.register(Doctor)
admin.site.register(Patient)
# admin.site.register(Appointment)
# admin.site.register(AIPrediction)

@admin.register(AIPrediction)
class AIPredictionAdmin(admin.ModelAdmin):
    list_display = ('appointment_id', 'predicted_diagnosis', 'confidence_score', 'model_version', 'status', 'created_at')
    list_filter = ('status', 'model_version')
    search_fields = ('predicted_diagnosis',)

@admin.register(Appointment)
class AppointmentAdmin(admin.ModelAdmin):
    list_display = ('doctor', 'patient', 'date_time', 'status')
    list_filter = ('status', 'date_time')
    search_fields = ('doctor__name', 'patient__name', 'reason')