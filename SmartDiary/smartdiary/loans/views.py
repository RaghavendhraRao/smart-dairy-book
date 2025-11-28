from django.shortcuts import render, redirect, get_object_or_404
from .models import LoanPerson, Loan   # <-- make sure correct model name
from employees.models import Employee
from django.contrib import messages
from django.http import JsonResponse, HttpResponse


def loan_home(request):
    persons = LoanPerson.objects.all()

    # Add computed total_due_amount
    for p in persons:
        p.total_due_amount = p.total_due()

    return render(request, 'loans/loan_home.html', {'persons': persons})


def add_loan(request):
    if request.method == "POST":
        person_id = request.POST.get("person")
        date = request.POST.get("date")
        amount = request.POST.get("amount")
        amount_type = request.POST.get("amount_type")
        transaction_type = request.POST.get("transaction_type")
        reason = request.POST.get("reason")

        # Determine whether selected is Employee or LoanPerson
        if person_id.startswith("emp_"):
            emp_id = int(person_id.replace("emp_", ""))
            employee = get_object_or_404(Employee, id=emp_id)

            # Create or fetch LoanPerson linked to this employee
            person, created = LoanPerson.objects.get_or_create(
                employee=employee,
                defaults={"name": f"{employee.first_name} {employee.last_name}"}
            )

        elif person_id.startswith("person_"):
            lp_id = int(person_id.replace("person_", ""))
            person = get_object_or_404(LoanPerson, id=lp_id)

        else:
            return HttpResponse("Invalid person type", status=400)

        # Save loan entry
        Loan.objects.create(
            person=person,
            date=date,
            amount=amount,
            amount_type=amount_type,
            transaction_type=transaction_type,
            reason=reason
        )

        return redirect("loans:loan_home")

    # GET request
    employees = Employee.objects.all().order_by("first_name")
    persons = LoanPerson.objects.filter(employee__isnull=True).order_by("name")

    return render(request, "loans/loan_form.html", {
        "employees": employees,
        "persons": persons
    })


def loan_history(request, person_id):
    person = get_object_or_404(LoanPerson, id=person_id)
    loans = person.loans.all().order_by('-date')
    total_due = person.total_due()

    return render(request, 'loans/loan_history.html', {
        'person': person,
        'loans': loans,
        'total_due': total_due
    })


def edit_loan(request, loan_id):
    loan = get_object_or_404(Loan, id=loan_id)

    if request.method == "POST":
        loan.date = request.POST.get('date')
        loan.amount = float(request.POST.get('amount'))
        loan.amount_type = request.POST.get('amount_type')
        loan.transaction_type = request.POST.get('transaction_type')
        loan.reason = request.POST.get('reason')
        loan.save()

        messages.success(request, "Loan updated successfully!")
        return redirect('loans:loan_history', person_id=loan.person.id)

    return render(request, 'loans/edit_loan.html', {'loan': loan})


def add_loan_person(request):
    """AJAX — Add a manual LoanPerson"""
    if request.method == "POST":
        name = request.POST.get("name")

        if not name:
            return JsonResponse({"error": "Name required"}, status=400)

        person, created = LoanPerson.objects.get_or_create(name=name)

        return JsonResponse({
            "id": person.id,
            "name": person.name,
            "created": created
        })

    return JsonResponse({"error": "Invalid request"}, status=400)


