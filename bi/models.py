from django.db import models
from ar.models import Application


class BenefitInfo(models.Model):
    """
    Table : BI_INFO
    Maintains citizen benefits payment status (monthly batch).
    """

    STATUS_SUCCESS = "SUCCESS"
    STATUS_FAILED = "FAILED"
    STATUS_PENDING = "PENDING"
    TRANSACTION_STATUS_CHOICES = (
        (STATUS_SUCCESS, "Success"),
        (STATUS_FAILED, "Failed"),
        (STATUS_PENDING, "Pending"),
    )

    benefit_id = models.AutoField(primary_key=True, db_column="BENEFIT_ID")
    case_num = models.ForeignKey(
        Application, 
        on_delete=models.CASCADE, 
        related_name="benefits", 
        db_column="CASE_NUM"
    )
    benefit_month_year = models.CharField(max_length=7, db_column="BENEFIT_MONTH_YEAR")  # e.g. "2026-08"
    benefit_amt = models.DecimalField(max_digits=12, decimal_places=2, db_column="BENEFIT_AMT")
    transaction_date = models.DateTimeField(null=True, blank=True, db_column="TRANSACTION_DATE")
    transaction_status = models.CharField(
        max_length=10,
        choices=TRANSACTION_STATUS_CHOICES,
        default=STATUS_PENDING,
        db_column="TRANSACTION_STATUS",
    )

    class Meta:
        db_table = "BI_INFO"
        verbose_name = "Benefit Info"
        verbose_name_plural = "Benefit Info"
        unique_together = ("case_num", "benefit_month_year")

    def __str__(self):
        return f"Case #{self.case_num_id} - {self.benefit_month_year} - {self.transaction_status}"