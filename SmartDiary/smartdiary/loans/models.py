from django.db import models
from employees.models import Employee
from django.utils import timezone

AMOUNT_TYPE_CHOICES = [
    ('Cash', 'Cash'),
    ('Cheque', 'Cheque'),
    ('Online', 'Online Transfer'),
    ('Other', 'Other'),
]

TRANSACTION_TYPE_CHOICES = [
    ('Sending', 'Sending'),     # You gave money → they owe you
    ('Receiving', 'Receiving'), # They gave money → your due reduces
]

class LoanPerson(models.Model):
    # Optional link to Employee
    employee = models.ForeignKey(Employee, null=True, blank=True, on_delete=models.SET_NULL)
    name = models.CharField(max_length=255)
    phone = models.CharField(max_length=20, blank=True, null=True)
    notes = models.TextField(blank=True, null=True)

    def __str__(self):
        return self.name

    def total_due(self):
        # Sum of all loan transactions
        total = sum([t.amount_signed() for t in self.loans.all()])
        return total

class Loan(models.Model):
    person = models.ForeignKey(LoanPerson, related_name='loans', on_delete=models.CASCADE)
    date = models.DateField(default=timezone.now)
    amount = models.FloatField()
    amount_type = models.CharField(max_length=20, choices=AMOUNT_TYPE_CHOICES)
    transaction_type = models.CharField(max_length=20, choices=TRANSACTION_TYPE_CHOICES)
    reason = models.TextField(blank=True, null=True)

    def amount_signed(self):
        # Sending = positive, Receiving = negative
        return self.amount if self.transaction_type == "Sending" else -self.amount

    def __str__(self):
        return f"{self.person.name} - {self.amount} ({self.transaction_type})"
