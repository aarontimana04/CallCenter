from rest_framework import serializers
from .models import Report, CaseSnapshot

class ReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Report
        fields = ['id','agent','client_id','client_dni','note','outcome','validated','created_at']
        read_only_fields = ['agent','validated','created_at']

class CaseSerializer(serializers.ModelSerializer):
    class Meta:
        model = CaseSnapshot
        fields = ['client_id','client_dni','last_outcome','updated_at']
