from django.db import models
from ar.models import Application


class EligibilityDetail(models.Model):
    """
    Table : ED_ELIG_DTLS
    Stores citizen eligibility determination results per plan.
    """

    STATUS_APPROVED = "APPROVED"
    STATUS_DENIED = "DENIED"
    STATUS_PENDING = "PENDING"
    PLAN_STATUS_CHOICES = (
        (STATUS_APPROVED, "Approved"),
        (STATUS_DENIED, "Denied"),
        (STATUS_PENDING, "Pending"),
    )

    ed_trace_id = models.AutoField(primary_key=True, db_column="ED_TRACE_ID")
    case_num = models.ForeignKey(
        Application, on_delete=models.CASCADE, related_name="eligibility_details", db_column="CASE_NUM"
    )
    plan_name = models.CharField(max_length=50, db_column="PLAN_NAME")
    plan_status = models.CharField(
        max_length=10, choices=PLAN_STATUS_CHOICES, default=STATUS_PENDING, db_column="PLAN_STATUS"
    )
    elig_start_date = models.DateField(null=True, blank=True, db_column="ELIG_START_DATE")
    elig_end_date = models.DateField(null=True, blank=True, db_column="ELIG_END_DATE")
    benefit_amt = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True, db_column="BENEFIT_AMT"
    )
    denial_reason = models.CharField(max_length=255, null=True, blank=True, db_column="DENIAL_REASON")
    created_date = models.DateTimeField(auto_now_add=True, db_column="CREATED_DATE")

    class Meta:
        db_table = "ED_ELIG_DTLS"
        verbose_name = "Eligibility Detail"
        verbose_name_plural = "Eligibility Details"

    def __str__(self):
        return f"Case #{self.case_num_id} - {self.plan_name} - {self.plan_status}"