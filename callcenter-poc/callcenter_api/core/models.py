from django.db import models
from django.contrib.auth import get_user_model
User = get_user_model()

class Report(models.Model):
    OUTCOME_CHOICES = [
        ('PAGO','Pagó'),
        ('PROMESA','Promesa de pago'),
        ('NO_CONTESTA','No contesta'),
        ('NO_PAGO','No pagó'),
    ]
    agent = models.ForeignKey(User, on_delete=models.PROTECT, related_name='reports')
    client_id = models.IntegerField()
    client_dni = models.CharField(max_length=12)
    note = models.TextField(blank=True, default='')
    outcome = models.CharField(max_length=12, choices=OUTCOME_CHOICES)
    validated = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ['-created_at']

class CaseSnapshot(models.Model):
    client_id = models.IntegerField(unique=True)
    client_dni = models.CharField(max_length=12)
    last_outcome = models.CharField(max_length=12, choices=Report.OUTCOME_CHOICES)
    updated_at = models.DateTimeField(auto_now=True)
