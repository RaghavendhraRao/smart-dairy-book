from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Employee
from attendance.models import Attendance
from datetime import date
from calendar import monthcalendar, month_name
import calendar
from loans.models import LoanPerson, Loan
import json

def employees_list(request):
    employees = Employee.objects.all().order_by('first_name')
    return render(request, 'employees/employees_list.html', {"employees": employees})


def add_employee(request):
    if request.method == "POST":
        Employee.objects.create(
            first_name=request.POST.get('first_name', '').strip(),
            last_name=request.POST.get('last_name', '').strip(),
            address=request.POST.get('address', '').strip(),
            phone=request.POST.get('phone', '').strip(),
            id_proof_type=request.POST.get('id_proof_type', '').strip(),
            id_number=request.POST.get('id_number', '').strip(),
            date_of_joining=request.POST.get('date_of_joining'),
            salary_type=request.POST.get('salary_type'),
            rate=float(request.POST.get('rate') or 0),
        )
        messages.success(request, "Employee added successfully")
        return redirect('employees_list')
    return redirect('employees_list')


def edit_employee(request, id):
    employee = get_object_or_404(Employee, id=id)

    if request.method == "POST":
        employee.first_name = request.POST.get('first_name', employee.first_name).strip()
        employee.last_name = request.POST.get('last_name', employee.last_name).strip()
        employee.address = request.POST.get('address', employee.address).strip()
        employee.phone = request.POST.get('phone', employee.phone).strip()
        employee.id_proof_type = request.POST.get('id_proof_type', employee.id_proof_type)
        employee.id_number = request.POST.get('id_number', employee.id_number).strip()
        doj = request.POST.get('date_of_joining')
        if doj:
            employee.date_of_joining = doj
        employee.salary_type = request.POST.get('salary_type', employee.salary_type)
        try:
            employee.rate = float(request.POST.get('rate', employee.rate))
        except ValueError:
            pass
        employee.save()

        messages.success(request, "Employee details updated successfully")
        return redirect('employee_detail', id=id)

    return render(request, 'employees/edit_employee.html', {'employee': employee})


def delete_employee(request, id):
    employee = get_object_or_404(Employee, id=id)
    employee.delete()
    messages.error(request, "Employee deleted")
    return redirect('employees_list')



def employee_detail(request, id):
    employee = get_object_or_404(Employee, id=id)
    today = date.today()
    attendance_qs = Attendance.objects.filter(employee=employee)

    # --- ATTENDANCE + EARNINGS (same as your logic) ---
    def count_weekdays(year, month):
        weeks = monthcalendar(year, month)
        return sum(1 for w in weeks for i in range(5) if w[i] != 0)

    monthly_counts = {}
    for m in attendance_qs.dates('date', 'month'):
        monthly_counts[(m.year, m.month)] = attendance_qs.filter(
            date__year=m.year, date__month=m.month).count()

    total_earned_all = 0.0
    monthly_earnings_list = []

    for i in range(12):
        yr = today.year
        mo = today.month - i
        while mo <= 0:
            mo += 12
            yr -= 1

        worked = monthly_counts.get((yr, mo), 0)
        if employee.salary_type == "Daily":
            earned = worked * float(employee.rate or 0)
        else:
            weekdays = count_weekdays(yr, mo)
            earned = 0 if weekdays == 0 else (float(employee.rate or 0) / weekdays) * worked

        monthly_earnings_list.append({
            "year": yr,
            "month": mo,
            "label": f"{calendar.month_name[mo]} {yr}",
            "worked": worked,
            "earned": round(earned, 2)
        })
        total_earned_all += earned

    cur_worked = monthly_counts.get((today.year, today.month), 0)
    if employee.salary_type == "Daily":
        cur_earned = cur_worked * float(employee.rate or 0)
    else:
        weekdays = count_weekdays(today.year, today.month)
        cur_earned = 0 if weekdays == 0 else (float(employee.rate or 0) / weekdays) * cur_worked

    # --- LOANS ---
    loan_person = LoanPerson.objects.filter(employee=employee).first()

    if loan_person:
        loan_total_due = loan_person.total_due()
        loan_entries = Loan.objects.filter(person=loan_person).order_by("-date")
    else:
        loan_total_due = 0
        loan_entries = []

    # Convert attendance queryset into list of date strings
    attendance_dates_json = json.dumps([
        a.date.strftime("%Y-%m-%d") for a in attendance_qs
    ])

    month_list = [
        "January", "February", "March", "April", "May", "June",
        "July", "August", "September", "October", "November", "December"
    ]

    context = {
        "employee": employee,
        "total_days": attendance_qs.count(),
        "total_earned": round(total_earned_all, 2),
        "this_month_worked": cur_worked,
        "this_month_earned": round(cur_earned, 2),
        "monthly_earnings_list": monthly_earnings_list[::-1],

        # Loans
        "loan_total_due": loan_total_due,
        "loan_entries": loan_entries,

        # Attendance calendar data
        'attendance_dates_json': attendance_dates_json,
        'year_list': range(2020, 2035),
        'month_list': month_list,
    }

    return render(request, "employees/employee_detail.html", context)


# add the attendace view details to display on popup