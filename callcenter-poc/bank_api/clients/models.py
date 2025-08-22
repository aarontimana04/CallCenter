from django.db import models

class Client(models.Model):
    CONDITION_CHOICES=[('DEBTOR','Deudor'),('NO_DEBTOR','No deudor')]
    dni = models.CharField(max_length=12, unique=True)
    full_name = models.CharField(max_length=120)
    phone = models.CharField(max_length=20, blank=True)
    account = models.CharField(max_length=34, blank=True)
    condition = models.CharField(max_length=10, choices=CONDITION_CHOICES, default='DEBTOR')
    comments = models.TextField(blank=True, default='')
    balance = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    updated_at = models.DateTimeField(auto_now=True)
    def __str__(self): return f"{self.full_name} ({self.dni})"

class Payment(models.Model):
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    txn_id = models.CharField(max_length=64, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
