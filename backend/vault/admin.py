from django.contrib import admin
from .models import Profile, Payee, PaymentCheck

admin.site.register(Profile)
admin.site.register(Payee)
admin.site.register(PaymentCheck)
