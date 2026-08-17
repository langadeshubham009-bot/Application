from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import NoticeViewSet, RunBatchAPIView, BatchStatusAPIView

router = DefaultRouter()
router.register("notices", NoticeViewSet, basename="notice")

urlpatterns = [
    path("batch/run/", RunBatchAPIView.as_view(), name="co-batch-run"),
    path("batch/status/", BatchStatusAPIView.as_view(), name="co-batch-status"),
    path("", include(router.urls)),
]