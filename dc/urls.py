from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView

from .views import *

# router = DefaultRouter()
# router.register("users", AccountViewSet, basename="user")
# router.register("plans", PlanViewSet, basename="plan")

urlpatterns = [
    path("applications/<int:case_num>/income/", IncomeAPIView.as_view(), name="income"),
    path("applications/<case_num>/education/", EducationAPIView.as_view(), name="education"),
    path("applications/<case_num>/children/", ChildrenAPIView.as_view(), name="children"),
    path("applications/children/<child_id>/",ChildDetailAPIView.as_view(), name="children_info"),
    path("applications/<case_num>/plan_selection/",PlanSelectionAPIView.as_view(), name="plan_selection"),
    path("applications/<case_num>/summary/",DCSummaryAPIView.as_view(),name="summary"),

    # path("", include(router.urls)),
]