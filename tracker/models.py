from django.db import models
from django.contrib.auth.models import User


class Application(models.Model):
    STATUS_CHOICES = [
        ('applied', 'Applied'),
        ('interview', 'Interview'),
        ('offer', 'Offer'),
        ('rejected', 'Rejected'),
    ]

    company = models.CharField(max_length=100)
    role = models.CharField(max_length=100)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='applied')
    applied_date = models.DateField()
    notes = models.TextField(blank=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True)
    interview_date = models.DateField(null=True, blank=True)
    interview_round = models.CharField(max_length=100, blank=True)
    job_link = models.URLField(blank=True)
    prep_checklist = models.JSONField(default=list, blank=True)

    def __str__(self):
        return f"{self.company} - {self.role}"