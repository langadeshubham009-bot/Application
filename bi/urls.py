from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import BenefitInfoViewSet, RunBIBatchAPIView, BIBatchStatusAPIView

router = DefaultRouter()
router.register("benefits", BenefitInfoViewSet, basename="benefit")

urlpatterns = [
    path("batch/run/", RunBIBatchAPIView.as_view(), name="bi-batch-run"),
    path("batch/status/", BIBatchStatusAPIView.as_view(), name="bi-batch-status"),
    path("", include(router.urls)),
]
