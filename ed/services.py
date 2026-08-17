"""
ED (Eligibility Determination) service layer.

Responsible for:
1. Pulling together everything DC collected for a case (income,
   education, children) plus the citizen's age from AR.
2. Running each selected plan's rule function (ed/rules.py) against
   that data.
3. Saving one ED_ELIG_DTLS row per plan with the result.
"""

import logging
from datetime import date, timedelta

from ar.models import Application
from common.exceptions import ApplicationNotFoundError, NoDataCollectedError, AlreadyDeterminedError
from dc.models import Income, Education, Child, PlanSelection
from .models import EligibilityDetail
from .rules import PLAN_RULE_MAP, DENIAL_REASONS, calculate_benefit, calculate_age

logger = logging.getLogger("ies")


def get_application_or_raise(case_num):
    try:
        return Application.objects.get(pk=case_num)
    except Application.DoesNotExist:
        logger.warning("ED operation attempted on unknown case_num=%s", case_num)
        raise ApplicationNotFoundError()


class EligibilityDeterminationService:

    @staticmethod
    def _build_context(application):
        """
        Gathers everything the rule functions need into one dict, so
        each rule function only has to know about ctx["income"] etc,
        not where that data actually lives (DC app, AR app...).
        """
        return {
            "income": Income.objects.filter(case_num=application).first(),
            "education": Education.objects.filter(case_num=application).first(),
            "children": list(Child.objects.filter(case_num=application)),
            "citizen_age": calculate_age(application.dob),
        }

    @staticmethod
    def determine(case_num, force=False):
        application = get_application_or_raise(case_num)

        plan_selections = PlanSelection.objects.filter(case_num=application).select_related("plan")
        if not plan_selections.exists():
            logger.warning("ED determine called with no plan selections. case_num=%s", case_num)
            raise NoDataCollectedError()

        existing = EligibilityDetail.objects.filter(case_num=application)
        if existing.exists():
            if not force:
                logger.info("ED already determined for case_num=%s, force not set", case_num)
                raise AlreadyDeterminedError()
            logger.info("Re-running ED for case_num=%s (force=true) — clearing old results", case_num)
            existing.delete()

        ctx = EligibilityDeterminationService._build_context(application)
        results = []

        for selection in plan_selections:
            plan_name = selection.plan.plan_name
            rule_fn = PLAN_RULE_MAP.get(plan_name)

            if rule_fn is None:
                # Defensive: a plan exists in IES_PLANS with a name we
                # don't have a rule for yet. Skip it, log loudly, but
                # don't crash the whole determination for other plans.
                logger.error("No eligibility rule defined for plan_name=%s — skipping", plan_name)
                continue

            is_eligible = rule_fn(ctx)

            if is_eligible:
                detail = EligibilityDetail.objects.create(
                    case_num=application,
                    plan_name=plan_name,
                    plan_status=EligibilityDetail.STATUS_APPROVED,
                    benefit_amt=calculate_benefit(plan_name, ctx),
                    elig_start_date=date.today(),
                    elig_end_date=date.today() + timedelta(days=365),
                )
                logger.info(
                    "APPROVED case_num=%s plan=%s benefit_amt=%s",
                    case_num, plan_name, detail.benefit_amt,
                )
            else:
                detail = EligibilityDetail.objects.create(
                    case_num=application,
                    plan_name=plan_name,
                    plan_status=EligibilityDetail.STATUS_DENIED,
                    denial_reason=DENIAL_REASONS.get(plan_name, "Did not meet plan eligibility criteria."),
                )
                logger.info(
                    "DENIED case_num=%s plan=%s reason=%s",
                    case_num, plan_name, detail.denial_reason,
                )

            results.append(detail)

        return results

    @staticmethod
    def get_results(case_num):
        application = get_application_or_raise(case_num)
        return EligibilityDetail.objects.filter(case_num=application).order_by("-created_date")