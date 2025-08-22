from rest_framework import serializers
from .models import Client, Payment

class ClientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Client
        fields = ['id','dni','full_name','phone','account','condition','comments','balance','updated_at']

class PaymentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment
        fields = ['id','client','amount','txn_id','created_at']

class ClientStatusSerializer(serializers.Serializer):
    condition = serializers.CharField()
    has_recent_payment = serializers.BooleanField()
    last_payment_amount = serializers.DecimalField(max_digits=12, decimal_places=2, required=False, allow_null=True)
    last_payment_at = serializers.DateTimeField(required=False, allow_null=True)
