from rest_framework import views, viewsets, status, permissions
from rest_framework.response import Response
from django.db import transaction
from .models import Report, CaseSnapshot
from .serializers import ReportSerializer, CaseSerializer
from . import bank_client

class DebtorsView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]
    def get(self, request):
        return Response(bank_client.list_debtors())

class ReportViewSet(viewsets.ModelViewSet):
    queryset = Report.objects.all()
    serializer_class = ReportSerializer
    permission_classes = [permissions.IsAuthenticated]
    def perform_create(self, serializer):
        with transaction.atomic():
            report = serializer.save(agent=self.request.user)
            CaseSnapshot.objects.update_or_create(
                client_id=report.client_id,
                defaults={'client_dni': report.client_dni, 'last_outcome': report.outcome},
            )
            if report.outcome == 'PAGO':
                try:
                    bank_client.set_condition(report.client_id, 'NO_DEBTOR', comments='Marcado pago por agente')
                except Exception:
                    pass

class CaseView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]
    def get(self, request):
        agg = {}
        for cs in CaseSnapshot.objects.all():
            agg.setdefault(cs.last_outcome, []).append(CaseSerializer(cs).data)
        return Response(agg)

class ValidationView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]
    def post(self, request):
        to_validate = Report.objects.filter(outcome='PAGO', validated=False)
        ok, pending = [], []
        for r in to_validate:
            try:
                st = bank_client.get_status(r.client_id)
                if st.get('has_recent_payment') or st.get('condition') == 'NO_DEBTOR':
                    r.validated = True; r.save(update_fields=['validated'])
                    CaseSnapshot.objects.update_or_create(
                        client_id=r.client_id,
                        defaults={'client_dni': r.client_dni, 'last_outcome': 'PAGO'},
                    )
                    ok.append(r.id)
                else:
                    pending.append(r.id)
            except Exception:
                pending.append(r.id)
        return Response({'validated_ids': ok, 'pending_ids': pending})
