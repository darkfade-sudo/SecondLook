from rest_framework import serializers
from .models import Payee, PaymentCheck, Profile

class PayeeSerializer(serializers.ModelSerializer):
    account_number = serializers.CharField(write_only=True)
    account_last4 = serializers.CharField(read_only=True)
    
    class Meta:
        model = Payee
        fields = ['id', 'name', 'known_domain', 'verified_phone', 'account_number', 'account_last4', 'typical_amount', 'last_verified_at', 'created_at']

class CheckSerializer(serializers.ModelSerializer):
    payee_phone = serializers.SerializerMethodField()
    created_by_name = serializers.SerializerMethodField()
    decided_by_name = serializers.SerializerMethodField()
    
    class Meta:
        model = PaymentCheck
        fields = [
            'id', 'payee_name', 'payee_phone', 'amount', 'account_last4', 
            'requester_email', 'message', 'risk_score', 'verdict', 'reasons', 
            'status', 'callback_done', 'callback_spoke_to', 'callback_note', 
            'callback_at', 'decided_at', 'decision_note', 'confirmed_fraud', 
            'created_by_name', 'decided_by_name', 'created_at'
        ]
        read_only_fields = ['risk_score', 'verdict', 'reasons', 'status', 'account_last4']

    def get_payee_phone(self, obj):
        return obj.payee.verified_phone if obj.payee else ""

    def get_created_by_name(self, obj):
        return obj.created_by.username if obj.created_by else ""

    def get_decided_by_name(self, obj):
        return obj.decided_by.username if obj.decided_by else ""

def user_data(user):
    profile, _ = Profile.objects.get_or_create(user=user, defaults={'business_name': 'Default Business', 'role': 'Owner'})
    return {
        "id": user.id,
        "username": user.username,
        "business_name": profile.business_name,
        "role": profile.role
    }
