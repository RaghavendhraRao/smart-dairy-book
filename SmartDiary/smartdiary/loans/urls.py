from django.urls import path
from . import views

app_name = 'loans'

urlpatterns = [
    path('', views.loan_home, name='loan_home'),
    path('add/', views.add_loan, name='add_loan'),
    path('history/<int:person_id>/', views.loan_history, name='loan_history'),
    path('edit/<int:loan_id>/', views.edit_loan, name='edit_loan'),
    path('add_person/', views.add_loan_person, name='add_loan_person'),  # optional: AJAX add person
]
