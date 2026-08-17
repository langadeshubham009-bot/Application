from django.urls import path, include
from rest_framework.routers import DefaultRouter

from .views import ApplicationRegistrationAPIView, ApplicationViewSet

router = DefaultRouter()
router.register("applications", ApplicationViewSet, basename="application")

urlpatterns = [
    path("register/", ApplicationRegistrationAPIView.as_view(), name="ar-register"),
    path("", include(router.urls))
]