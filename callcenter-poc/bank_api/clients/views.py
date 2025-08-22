from rest_framework import viewsets, mixins
from rest_framework.decorators import action
from rest_framework.response import Response
from django.utils import timezone
from datetime import timedelta
from .models import Client, Payment
from .serializers import ClientSerializer, PaymentSerializer, ClientStatusSerializer

class ClientViewSet(viewsets.ModelViewSet):
    queryset = Client.objects.all().order_by('id')
    serializer_class = ClientSerializer

    def get_queryset(self):
        qs = super().get_queryset()
        cond = self.request.query_params.get('condition')
        dni = self.request.query_params.get('dni')
        if cond: qs = qs.filter(condition=cond)
        if dni: qs = qs.filter(dni=dni)
        return qs

    @action(detail=True, methods=['patch'])
    def set_condition(self, request, pk=None):
        client = self.get_object()
        cond = request.data.get('condition')
        comments = request.data.get('comments', '')
        if cond not in ('DEBTOR','NO_DEBTOR'):
            return Response({'detail':'invalid condition'}, status=400)
        client.condition = cond
        if comments: client.comments = comments
        client.save()
        return Response(ClientSerializer(client).data)

    @action(detail=True, methods=['get'])
    def status(self, request, pk=None):
        client = self.get_object()
        last = client.payments.order_by('-created_at').first()
        data = {
            'condition': client.condition,
            'has_recent_payment': bool(last and last.created_at >= timezone.now()-timedelta(days=7)),
            'last_payment_amount': getattr(last,'amount', None),
            'last_payment_at': getattr(last,'created_at', None),
        }
        return Response(ClientStatusSerializer(data).data)

class PaymentViewSet(mixins.CreateModelMixin, mixins.ListModelMixin, viewsets.GenericViewSet):
    queryset = Payment.objects.all().select_related('client').order_by('-created_at')
    serializer_class = PaymentSerializer
