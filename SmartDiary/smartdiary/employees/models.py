from django.db import models

class Employee(models.Model):
    ID_PROOF_CHOICES = [
        ('Aadhar', 'Aadhar Card'),
        ('DL', 'Driving Licence'),
    ]

    SALARY_TYPE_CHOICES = [
        ('Daily', 'Daily'),
        ('Weekly', 'Weekly'),
        ('Monthly', 'Monthly'),
    ]

    first_name = models.CharField(max_length=50)
    last_name = models.CharField(max_length=50)
    address = models.TextField()
    phone = models.CharField(max_length=15)
    id_proof_type = models.CharField(max_length=20, choices=ID_PROOF_CHOICES)
    id_number = models.CharField(max_length=50)
    date_of_joining = models.DateField()
    salary_type = models.CharField(max_length=20, choices=SALARY_TYPE_CHOICES)
    rate = models.FloatField()

    def __str__(self):
        return f"{self.first_name} {self.last_name}"
