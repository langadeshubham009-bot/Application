"""
DC (Data Collection) service layer.

Responsible for saving citizen income, education, children, and plan
selection against a case_num — always guarding that the case_num
actually exists first.
"""

import logging

from ar.models import Application
from common.exceptions import ApplicationNotFoundError
from .models import Income, Education, Child, PlanSelection

logger = logging.getLogger("ies")


def get_application_or_raise(case_num):
    try:
        return Application.objects.get(pk=case_num)
    except Application.DoesNotExist:
        logger.warning("DC operation attempted on unknown case_num=%s", case_num)
        raise ApplicationNotFoundError()


class DataCollectionService:

    @staticmethod
    def save_income(case_num, validated_data):
        application = get_application_or_raise(case_num)
        # One income record per case — update if it already exists,
        # otherwise create. update_or_create() does exactly this in one call.
        income, created = Income.objects.update_or_create(
            case_num=application, defaults=validated_data
        )
        logger.info("Income %s for case_num=%s", "created" if created else "updated", case_num)
        return income

    @staticmethod
    def save_education(case_num, validated_data):
        application = get_application_or_raise(case_num)
        education, created = Education.objects.update_or_create(
            case_num=application, defaults=validated_data
        )
        logger.info("Education %s for case_num=%s", "created" if created else "updated", case_num)
        return education

    @staticmethod
    def add_child(case_num, validated_data):
        application = get_application_or_raise(case_num)
        child = Child.objects.create(case_num=application, **validated_data)
        logger.info("Child added for case_num=%s, child_id=%s", case_num, child.child_id)
        return child

    @staticmethod
    def list_children(case_num):
        get_application_or_raise(case_num)
        return Child.objects.filter(case_num=case_num)

    @staticmethod
    def remove_child(child_id):
        try:
            child = Child.objects.get(pk=child_id)
        except Child.DoesNotExist:
            logger.warning("Attempted to delete unknown child_id=%s", child_id)
            raise ApplicationNotFoundError("Child record not found.")
        case_num = child.case_num_id
        child.delete()
        logger.info("Child %s removed from case_num=%s", child_id, case_num)

    @staticmethod
    def select_plans(case_num, plan_ids):
        application = get_application_or_raise(case_num)
        # Clear previous selections and set fresh ones — simplest correct
        # behavior for "citizen changed their mind about which plans to apply for".
        PlanSelection.objects.filter(case_num=application).delete()
        selections = [
            PlanSelection(case_num=application, plan_id=plan_id) for plan_id in plan_ids
        ]
        PlanSelection.objects.bulk_create(selections)
        logger.info("Plan selection set for case_num=%s: %s", case_num, plan_ids)
        return PlanSelection.objects.filter(case_num=application)

    @staticmethod
    def get_summary(case_num):
        application = get_application_or_raise(case_num)
        return {
            "case_num": application.case_num,
            "income": Income.objects.filter(case_num=application).first(),
            "education": Education.objects.filter(case_num=application).first(),
            "children": Child.objects.filter(case_num=application),
            "selected_plans": PlanSelection.objects.filter(case_num=application),
        }