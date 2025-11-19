from django.urls import path
from . import views

urlpatterns = [
    path('', views.employees_list, name="employees_list"),
    path('add/', views.add_employee, name="add_employee"),
    path('delete/<int:id>/', views.delete_employee, name="delete_employee"),
    path('view/<int:id>/', views.employee_detail, name="employee_detail"),
    path('employee/<int:id>/edit/', views.edit_employee, name='edit_employee'),

]
