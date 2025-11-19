# attendance/urls.py
from django.urls import path
from . import views

app_name = 'attendance'

urlpatterns = [
    path('', views.attendance_home, name='attendance_home'),
    path('add/', views.add_attendance, name='add_attendance'),
    path('calendar/<int:employee_id>/', views.employee_calendar, name='employee_calendar'),
    path('calendar/<int:employee_id>/save/', views.save_employee_attendance, name='update_employee_attendance'),
    path('calendar/bulk/', views.add_attendance_calendar, name='add_attendance_calendar'),
    path('calendar/bulk/save/', views.save_bulk_attendance, name='save_bulk_attendance'),
    path('delete/<int:employee_id>/month/', views.delete_employee_month, name='delete_employee_month'),
]
