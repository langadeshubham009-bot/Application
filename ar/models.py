from django.db import models
from accounts.models import User


class Application(models.Model):
    """
    Table name : IES_APPS
    Stores citizen application details, created after successful
    SSA-WEB SSN verification during Application Registration (AR).
    """

    case_num = models.AutoField(primary_key=True, db_column="CASE_NUM")
    name = models.CharField(max_length=150, db_column="NAME")
    email = models.EmailField(db_column="EMAIL")
    phno = models.CharField(max_length=15, db_column="PHNO")
    dob = models.DateField(db_column="DOB")
    ssn = models.CharField(max_length=11, db_column="SSN")
    state_name = models.CharField(max_length=50, db_column="STATE_NAME")
    city_name = models.CharField(max_length=100, db_column="CITY_NAME")
    house_num = models.CharField(max_length=50, db_column="HOUSE_NUM")

    created_by = models.ForeignKey(
        User, on_delete=models.PROTECT, related_name="applications_created", db_column="CREATED_BY"
    )
    created_date = models.DateTimeField(auto_now_add=True, db_column="CREATED_DATE")

    class Meta:
        db_table = "IES_APPS"
        verbose_name = "Application"
        verbose_name_plural = "Applications"

    def __str__(self):
        return f"Case #{self.case_num} - {self.name}"