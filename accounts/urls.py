from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views import AccountViewSet, PlanViewSet, LoginAPIView, DashboardAPIView

router = DefaultRouter()
router.register("users", AccountViewSet, basename="user")
router.register("plans", PlanViewSet, basename="plan")

urlpatterns = [
    path("login/", LoginAPIView.as_view(), name="login"),
    path("token/refresh/", TokenRefreshView.as_view(), name="token_refresh"),
    path("dashboard/", DashboardAPIView.as_view(), name="dashboard"),
    path("", include(router.urls)),
]