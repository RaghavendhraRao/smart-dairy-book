# attendance/views.py
from django.shortcuts import render, redirect, get_object_or_404
from .models import Attendance
from employees.models import Employee
from django.contrib import messages
import calendar
from datetime import date, datetime, timedelta
from django.db.models import Count
from django.urls import reverse
from django.views.decorators.http import require_POST
import json

# -------------------------------
# Helper util
# -------------------------------
def parse_date_str(s):
    """
    Accepts 'YYYY-MM-DD' and returns date object.
    """
    return datetime.strptime(s, "%Y-%m-%d").date()

# -------------------------------
# 1) Attendance Home (History)
# -------------------------------
def attendance_home(request):
    """
    Shows all employees and total working days for selected month/year.
    """
    # Get month/year from GET params, default to current
    try:
        month = int(request.GET.get("month", date.today().month))
        year = int(request.GET.get("year", date.today().year))
    except (ValueError, TypeError):
        month = date.today().month
        year = date.today().year

    today = date.today()

    # employees
    employees = Employee.objects.all().order_by('first_name', 'last_name')

    # pre-calc attendance counts per employee for the selected month
    attendance_qs = Attendance.objects.filter(
        date__year=year,
        date__month=month
    ).values('employee').annotate(days=Count('id'))

    counts = {item['employee']: item['days'] for item in attendance_qs}

    rows = []
    for emp in employees:
        rows.append({
            'employee': emp,
            'days': counts.get(emp.id, 0)
        })

    # month/year dropdowns
    months = list(range(1, 13))
    years = list(range(today.year - 5, today.year + 6))

    context = {
        'rows': rows,
        'month': month,
        'year': year,
        'month_name': calendar.month_name[month],
        'months': months,
        'years': years,
    }
    return render(request, 'attendance/attendance_home.html', context)



# -------------------------------
# 2) Bulk marking flow - Step 1: select employees & month/year
# -------------------------------
def add_attendance(request):
    employees = Employee.objects.all().order_by('first_name', 'last_name')

    if request.method == "POST":
        selected_ids = request.POST.getlist("employees")
        selected_month = request.POST.get("month")
        selected_year = request.POST.get("year")

        if not selected_ids:
            messages.error(request, "Please select at least one employee.")
            return redirect(reverse('attendance:add_attendance'))

        request.session['bulk_attendance'] = {
            'employee_ids': selected_ids,
            'month': int(selected_month),
            'year': int(selected_year),
        }
        return redirect(reverse('attendance:add_attendance_calendar'))

    months = list(range(1,13))
    years = list(range(date.today().year - 3, date.today().year + 6))  # 3 years back to +5 years
    context = {
        'employees': employees,
        'default_month': date.today().month,
        'default_year': date.today().year,
        'months': months,
        'years': years,
    }
    return render(request, 'attendance/select_employees.html', context)



# -------------------------------
# 3) Bulk marking flow - Step 2: show calendar to toggle dates (manual save)
# -------------------------------
def add_attendance_calendar(request):
    sess = request.session.get('bulk_attendance')
    if not sess:
        messages.error(request, "No employees selected. Please select employees first.")
        return redirect(reverse('attendance:add_attendance'))

    employee_ids = sess.get('employee_ids', [])
    month = sess.get('month', date.today().month)
    year = sess.get('year', date.today().year)

    employees = Employee.objects.filter(id__in=employee_ids).order_by('first_name')

    # build month calendar
    month_cal = calendar.monthcalendar(year, month)

    # Prepare set of dates already present for these employees.
    # We will display checked state if **any** of the selected employees has attendance that day.
    attendance_qs = Attendance.objects.filter(
        employee__in=employees,
        date__year=year,
        date__month=month
    ).values_list('date', flat=True)

    present_days = {d.day for d in attendance_qs}

    context = {
        'employees': employees,
        'month': month,
        'year': year,
        'calendar': month_cal,
        'present_days': present_days,
    }
    return render(request, 'attendance/calendar_bulk.html', context)


# -------------------------------
# 4) Save bulk attendance (manual save) - creates rows for each selected employee
# -------------------------------
@require_POST
def save_bulk_attendance(request):
    sess = request.session.get('bulk_attendance')
    if not sess:
        messages.error(request, "Session expired. Please re-select employees.")
        return redirect(reverse('attendance:add_attendance'))

    employee_ids = sess.get('employee_ids', [])
    month = sess.get('month', date.today().month)
    year = sess.get('year', date.today().year)

    employees = Employee.objects.filter(id__in=employee_ids)

    # marked_dates are sent as date strings "YYYY-MM-DD"
    marked_dates = request.POST.getlist('marked_dates')  # list of strings

    # convert strings to date objects
    parsed_dates = []
    for ds in marked_dates:
        try:
            parsed_dates.append(parse_date_str(ds))
        except Exception:
            # ignore invalid formats
            pass

    # For safety: we will create attendance entries for each employee for each parsed_date.
    # We will not delete existing entries (so Save acts as "merge"). If you want "replace", we can delete month first.
    created = 0
    for emp in employees:
        for d in parsed_dates:
            att, created_flag = Attendance.objects.get_or_create(employee=emp, date=d, defaults={'present': True})
            if created_flag:
                created += 1

    messages.success(request, f"Saved attendance for {len(employees)} employee(s). New records created: {created}")
    # Remove session selection
    request.session.pop('bulk_attendance', None)
    return redirect(reverse('attendance:attendance_home'))


# -------------------------------
# 5) Single employee calendar view (with month/year dropdown and manual update)
# -------------------------------
def employee_calendar(request, employee_id):
    """
    Single employee calendar view with month/year dropdown.
    Supports viewing and toggling attendance before saving.
    """
    employee = get_object_or_404(Employee, id=employee_id)
    today = date.today()

    # GET params for viewing
    month = request.GET.get("month")
    year = request.GET.get("year")
    try:
        month = int(month) if month else today.month
        year = int(year) if year else today.year
    except (ValueError, TypeError):
        month = today.month
        year = today.year

    # Month calendar
    month_cal = calendar.monthcalendar(year, month)

    # Attendance for this employee in selected month
    attendance_qs = Attendance.objects.filter(
        employee=employee,
        date__year=year,
        date__month=month
    ).values_list('date', flat=True)
    present_days = {d.day for d in attendance_qs}

    # Stats
    total_days = len(present_days)

    # Dropdowns
    months = list(range(1, 13))
    years = list(range(today.year - 5, today.year + 6))

    context = {
        'employee': employee,
        'month': month,
        'year': year,
        'calendar': month_cal,
        'present_days': json.dumps(list(present_days)),
        'total_days': total_days,
        'months': months,
        'years': years,
    }
    return render(request, 'attendance/employee_calendar.html', context)


# -------------------------------
# 6) Save single employee attendance for the selected month (manual save)
# -------------------------------
@require_POST
def save_employee_attendance(request, employee_id):
    employee = get_object_or_404(Employee, id=employee_id)

    # month & year should be provided in form
    month = int(request.POST.get('month', date.today().month))
    year = int(request.POST.get('year', date.today().year))

    # marked dates come as list of YYYY-MM-DD strings
    marked_dates = request.POST.getlist('marked_dates')
    parsed_dates = []
    for ds in marked_dates:
        try:
            parsed_dates.append(parse_date_str(ds))
        except Exception:
            pass

    # We'll replace the month: delete existing attendance entries for that employee/month,
    # then create entries for each selected date.
    Attendance.objects.filter(employee=employee, date__year=year, date__month=month).delete()

    for d in parsed_dates:
        Attendance.objects.create(employee=employee, date=d, present=True)

    messages.success(request, f"Attendance for {employee.first_name} {employee.last_name} saved ({len(parsed_dates)} days).")
    # # Redirect back to the calendar view (preserve month/year)
    # return redirect(reverse('attendance:employee_calendar', args=[employee.id]) + f'?month={month}&year={year}')

    # Redirect to home page to reflect updated data
    return redirect('attendance:attendance_home')

# -------------------------------
# 7) Delete employee's attendance for the selected month
# -------------------------------
@require_POST
def delete_employee_month(request, employee_id):
    employee = get_object_or_404(Employee, id=employee_id)
    month = int(request.POST.get('month', date.today().month))
    year = int(request.POST.get('year', date.today().year))

    Attendance.objects.filter(employee=employee, date__year=year, date__month=month).delete()
    messages.success(request, f"Deleted attendance for {employee.first_name} {employee.last_name} for {calendar.month_name[month]} {year}.")
    return redirect(reverse('attendance:attendance_home'))
