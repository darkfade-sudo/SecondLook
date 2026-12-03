from django.contrib.auth.models import User
from django.db import models

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    business_name = models.CharField(max_length=255)
    role = models.CharField(max_length=50, default='Clerk')

class Payee(models.Model):
    business_name = models.CharField(max_length=255)
    name = models.CharField(max_length=255)
    known_domain = models.CharField(max_length=255, blank=True)
    verified_phone = models.CharField(max_length=50, blank=True)
    account_hash = models.CharField(max_length=64)
    account_last4 = models.CharField(max_length=4)
    typical_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    last_verified_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

class PaymentCheck(models.Model):
    business_name = models.CharField(max_length=255)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_checks')
    payee = models.ForeignKey(Payee, on_delete=models.SET_NULL, null=True, blank=True)
    payee_name = models.CharField(max_length=255)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    account_hash = models.CharField(max_length=64)
    account_last4 = models.CharField(max_length=4)
    requester_email = models.EmailField()
    message = models.TextField(blank=True)
    risk_score = models.IntegerField(default=0)
    verdict = models.CharField(max_length=20, default='APPROVE')
    reasons = models.JSONField(default=list)
    status = models.CharField(max_length=20, default='pending')
    callback_done = models.BooleanField(default=False)
    callback_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='callback_checks')
    callback_spoke_to = models.CharField(max_length=255, blank=True)
    callback_note = models.TextField(blank=True)
    callback_at = models.DateTimeField(null=True, blank=True)
    decided_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='decided_checks')
    decided_at = models.DateTimeField(null=True, blank=True)
    decision_note = models.TextField(blank=True)
    confirmed_fraud = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
