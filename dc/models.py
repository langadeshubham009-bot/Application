from django.db import models
from ar.models import Application
from accounts.models import Plan


class PlanSelection(models.Model):
    """
    Table : DC_PLAN_SELECTION
    Stores citizen selected plan info.
    """

    plan_selection_id = models.AutoField(primary_key=True, db_column="PLAN_SELECTION_ID")
    case_num = models.ForeignKey(
        Application, on_delete=models.CASCADE, related_name="plan_selections", db_column="CASE_NUM"
    )
    plan = models.ForeignKey(
        Plan, on_delete=models.PROTECT, related_name="selections", db_column="PLAN_ID"
    )

    class Meta:
        db_table = "DC_PLAN_SELECTION"
        verbose_name = "Plan Selection"
        verbose_name_plural = "Plan Selections"
        unique_together = ("case_num", "plan")

    def __str__(self):
        return f"Case #{self.case_num_id} -> {self.plan.plan_name}"


class Income(models.Model):
    """
    Table : DC_INCOME
    Stores citizen income info.
    """

    income_id = models.AutoField(primary_key=True, db_column="INCOME_ID")
    salary_income = models.DecimalField(max_digits=12, decimal_places=2, default=0, db_column="SALARY_INCOME")
    rent_income = models.DecimalField(max_digits=12, decimal_places=2, default=0, db_column="RENT_INCOME")
    property_income = models.DecimalField(max_digits=12, decimal_places=2, default=0, db_column="PROPERTY_INCOME")
    case_num = models.ForeignKey(
        Application, on_delete=models.CASCADE, related_name="income_details", db_column="CASE_NUM"
    )

    class Meta:
        db_table = "DC_INCOME"
        verbose_name = "Income Detail"
        verbose_name_plural = "Income Details"

    def __str__(self):
        return f"Income for Case #{self.case_num_id}"


class Education(models.Model):
    """
    Table : DC_EDUCATION
    Stores citizen education info.
    """

    education_id = models.AutoField(primary_key=True, db_column="EDUCATION_ID")
    highest_degree = models.CharField(max_length=100, db_column="HIGHEST_DEGREE")
    graduation_year = models.PositiveIntegerField(null=True, blank=True, db_column="GRADUATION_YEAR")
    university = models.CharField(max_length=150, blank=True, db_column="UNIVERSITY")
    case_num = models.ForeignKey(
        Application, on_delete=models.CASCADE, related_name="education_details", db_column="CASE_NUM"
    )

    class Meta:
        db_table = "DC_EDUCATION"
        verbose_name = "Education Detail"
        verbose_name_plural = "Education Details"

    def __str__(self):
        return f"Education for Case #{self.case_num_id}"


class Child(models.Model):
    """
    Table : DC_CHILDREN
    Stores citizen children info.
    """

    child_id = models.AutoField(primary_key=True, db_column="CHILD_ID")
    child_name = models.CharField(max_length=150, db_column="CHILD_NAME")
    child_dob = models.DateField(db_column="CHILD_DOB")
    child_ssn = models.CharField(max_length=11, db_column="CHILD_SSN")
    case_num = models.ForeignKey(
        Application, on_delete=models.CASCADE, related_name="children", db_column="CASE_NUM"
    )

    class Meta:
        db_table = "DC_CHILDREN"
        verbose_name = "Child"
        verbose_name_plural = "Children"

    def __str__(self):
        return f"{self.child_name} (Case #{self.case_num_id})"