"""
BI (Benefit Issuance) service layer.

Monthly workflow:
1. Find every case with at least one APPROVED eligibility result that
   hasn't been paid yet THIS month (no BenefitInfo row for this
   case_num + benefit_month_year).
2. Sum all of that citizen's approved benefit amounts into ONE payment
   (matches your BI_INFO table design — one row per case per month,
   not per plan).
3. Write all pending citizens into a single CSV payment file.
4. Upload that one file to the SFTP server.
5. Record a BenefitInfo row per citizen with SUCCESS/FAILED depending
   on whether the upload worked.
"""

import csv
import logging
import os
from datetime import date

from django.conf import settings
from django.db.models import Sum
from django.utils import timezone

from ar.models import Application
from ed.models import EligibilityDetail
from .models import BenefitInfo
from .sftp_client import upload_payment_file
from common.exceptions import FTPUploadError

logger = logging.getLogger("ies")


def current_month_year() -> str:
    return date.today().strftime("%Y-%m")


class BIBatchService:

    @staticmethod
    def get_pending_cases(month_year=None):
        """
        Cases with an APPROVED eligibility result that don't already
        have a BenefitInfo row for this month.
        """
        month_year = month_year or current_month_year()

        approved_case_nums = set(
            EligibilityDetail.objects.filter(plan_status=EligibilityDetail.STATUS_APPROVED)
            .values_list("case_num_id", flat=True)
            .distinct()
        )
        already_paid_case_nums = set(
            BenefitInfo.objects.filter(benefit_month_year=month_year).values_list("case_num_id", flat=True)
        )
        pending_case_nums = approved_case_nums - already_paid_case_nums

        return Application.objects.filter(case_num__in=pending_case_nums)

    @staticmethod
    def pending_count(month_year=None):
        return BIBatchService.get_pending_cases(month_year).count()

    @staticmethod
    def calculate_total_benefit(application):
        total = EligibilityDetail.objects.filter(
            case_num=application, plan_status=EligibilityDetail.STATUS_APPROVED
        ).aggregate(total=Sum("benefit_amt"))["total"]
        return total or 0

    @staticmethod
    def generate_payment_file(applications, month_year):
        """
        Writes one CSV file covering every pending citizen this run.

        NOTE: no bank account/routing number field exists anywhere in
        our data model (AR/DC never collect it) — a real system would
        need to collect that during Data Collection and include it
        here instead of/alongside SSN. Flagging this rather than
        inventing a fake field.

        SECURITY NOTE: this file contains full SSNs. It's written to a
        local staging directory, uploaded over SFTP (encrypted), and
        should be deleted locally after a successful upload (done by
        the caller) — never left sitting on disk longer than needed.
        """
        staging_dir = os.path.join(settings.MEDIA_ROOT, "bi_staging")
        os.makedirs(staging_dir, exist_ok=True)

        filename = f"benefit_payments_{month_year}.csv"
        filepath = os.path.join(staging_dir, filename)

        with open(filepath, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["case_num", "name", "ssn", "phone", "benefit_amt"])
            for application in applications:
                total = BIBatchService.calculate_total_benefit(application)
                writer.writerow(
                    [application.case_num, application.name, application.ssn, application.phno, f"{total:.2f}"]
                )

        logger.info("Payment file generated: %s (%s citizens)", filepath, len(applications))
        return filepath, filename

    @staticmethod
    def run_batch(month_year=None):
        month_year = month_year or current_month_year()
        applications = list(BIBatchService.get_pending_cases(month_year))

        if not applications:
            logger.info("BI batch run: no pending approved cases for %s.", month_year)
            return {"month_year": month_year, "total": 0, "succeeded": 0, "failed": 0, "uploaded": None}

        logger.info("BI batch starting for %s. pending_cases=%s", month_year, len(applications))

        filepath, filename = BIBatchService.generate_payment_file(applications, month_year)

        upload_succeeded = True
        upload_error = None
        try:
            upload_payment_file(filepath, filename)
        except FTPUploadError as e:
            upload_succeeded = False
            upload_error = str(e)
            logger.error("BI batch upload failed for %s: %s", month_year, upload_error)
        finally:
            # Never leave a file full of SSNs sitting on local disk
            # longer than necessary, whether the upload succeeded or not.
            if os.path.exists(filepath):
                os.remove(filepath)
                logger.info("Local staging file removed: %s", filepath)

        succeeded = 0
        failed = 0
        status_value = BenefitInfo.STATUS_SUCCESS if upload_succeeded else BenefitInfo.STATUS_FAILED

        for application in applications:
            total = BIBatchService.calculate_total_benefit(application)
            BenefitInfo.objects.create(
                case_num=application,
                benefit_month_year=month_year,
                benefit_amt=total,
                transaction_date=timezone.now() if upload_succeeded else None,
                transaction_status=status_value,
            )
            if upload_succeeded:
                succeeded += 1
            else:
                failed += 1

        logger.info(
            "BI batch complete for %s. total=%s succeeded=%s failed=%s uploaded=%s",
            month_year, len(applications), succeeded, failed, upload_succeeded,
        )

        return {
            "month_year": month_year,
            "total": len(applications),
            "succeeded": succeeded,
            "failed": failed,
            "uploaded": upload_succeeded,
            "upload_error": upload_error,
        }
