from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DebtorsView, ReportViewSet, CaseView, ValidationView

router = DefaultRouter()
router.register(r'reports', ReportViewSet, basename='reports')
urlpatterns = [
    path('debtors/', DebtorsView.as_view()),
    path('cases/', CaseView.as_view()),
    path('validate/payments/', ValidationView.as_view()),
]
urlpatterns += router.urls
