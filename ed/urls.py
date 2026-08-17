from django.urls import path
from .views import DetermineEligibilityAPIView, EligibilityResultsAPIView

urlpatterns = [
    path("applications/<int:case_num>/determine/", DetermineEligibilityAPIView.as_view(), name="ed-determine"),
    path("applications/<int:case_num>/results/", EligibilityResultsAPIView.as_view(), name="ed-results"),
]