"""
ED (Eligibility Determination) rules.

These are the exact "Plan wise Conditions" from your project doc,
written as plain Python functions instead of stored in the database
(see our earlier discussion — rules are fixed business logic here,
not something admins configure through the UI).

IMPORTANT — assumptions made where the doc's data model doesn't give
us an explicit field:
1. "employment_income" in the doc = Income.salary_income in our model.
2. "is_employed" isn't a field we collect — we treat salary_income > 0
   as employed, salary_income == 0 (or no income record) as unemployed.
   If you later add an explicit employment-status field in DC, swap
   the check in check_riw() below to use it instead — this is a
   documented placeholder, not a hidden guess.
3. "graduated" isn't a boolean either — we treat having an Education
   record with a highest_degree or graduation_year filled in as
   "graduated". Same caveat as above.
4. benefit_amt calculation isn't specified in the doc at all — the
   figures in calculate_benefit() below are placeholder formulas so
   the pipeline has *something* to show end-to-end. Replace with the
   real RI benefit formula when you have it (probably from a separate
   business/policy document, not something ED reverse-engineers).
"""

from datetime import date
from decimal import Decimal


def calculate_age(dob: date) -> int:
    today = date.today()
    return today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))


# ---------------------------------------------------------------------------
# Plan-wise eligibility rules
# Each function receives a single "ctx" dict (built in ed/services.py) and
# returns True (eligible) or False (not eligible).
# ---------------------------------------------------------------------------

def check_snap(ctx) -> bool:
    """SNAP Condition: If employment_income <= 300$ then eligible."""
    income = ctx["income"]
    return income is not None and income.salary_income <= Decimal("300")


def check_ccap(ctx) -> bool:
    """CCAP Condition: income <=300 AND kids count > 0 AND each kid age <=16."""
    income = ctx["income"]
    children = ctx["children"]
    if income is None or income.salary_income > Decimal("300"):
        return False
    if not children:
        return False
    return all(calculate_age(child.child_dob) <= 16 for child in children)


def check_medicaid(ctx) -> bool:
    """Medicaid: income <=300 AND (property_income + rent_income) == 0."""
    income = ctx["income"]
    if income is None:
        return False
    if income.salary_income > Decimal("300"):
        return False
    return (income.property_income + income.rent_income) == Decimal("0")


def check_medicare(ctx) -> bool:
    """Medicare: citizen age >= 65."""
    return ctx["citizen_age"] >= 65


def check_riw(ctx) -> bool:
    """RIW: citizen is un-employed AND graduated. See assumptions above."""
    income = ctx["income"]
    education = ctx["education"]
    is_employed = bool(income and income.salary_income > 0)
    is_graduated = bool(education and (education.graduation_year or education.highest_degree))
    return (not is_employed) and is_graduated


PLAN_RULE_MAP = {
    "SNAP": check_snap,
    "CCAP": check_ccap,
    "MEDICAID": check_medicaid,
    "MEDICARE": check_medicare,
    "RIW": check_riw,
}


DENIAL_REASONS = {
    "SNAP": "Employment income exceeds $300.",
    "CCAP": "Employment income exceeds $300, or no children aged 16 or under.",
    "MEDICAID": "Employment income exceeds $300, or property/rent income is not zero.",
    "MEDICARE": "Citizen age is below 65.",
    "RIW": "Citizen is employed, or has not graduated.",
}


def calculate_benefit(plan_name: str, ctx) -> Decimal:
    """
    PLACEHOLDER benefit formulas — see module docstring point 4.
    Replace with real RI benefit calculation once available.
    """
    income = ctx["income"]
    children = ctx["children"]

    if plan_name == "SNAP":
        salary = income.salary_income if income else Decimal("0")
        return max(Decimal("0"), Decimal("300") - salary)
    if plan_name == "CCAP":
        return Decimal("200") * len(children)
    if plan_name == "MEDICAID":
        return Decimal("150")
    if plan_name == "MEDICARE":
        return Decimal("500")
    if plan_name == "RIW":
        return Decimal("250")
    return Decimal("0")