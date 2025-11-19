from django.db import models
from employees.models import Employee   # if employees app contains Employee model

class Attendance(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name="attendance_records")
    date = models.DateField()
    present = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.employee} - {self.date}"
