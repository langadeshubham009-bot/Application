"""
AR (Application Registration) service layer.

Responsible for:
1. Calling the local SSN validation service to look up the citizen's
   SSN and confirm their state of residence.
2. Creating an Application (IES_APPS row) only if the SSN is found AND
   the citizen's state matches the required state (RI).
"""

import logging

import requests
from django.conf import settings

from common.exceptions import (
    SSNServiceError,
    SSNNotFoundError,
    CitizenNotEligibleStateError,
    DuplicateApplicationError,
)
from .models import Application

logger = logging.getLogger("ies")


class SSNVerificationService:
    """
    Wraps all communication with the local SSN validation service
    (POST {SSN_API_BASE_URL}/citizens/validate-ssn/).

    Isolated in its own class so AR service logic doesn't need to know
    HTTP details (timeouts, request/response shape) — it just asks
    "is this SSN a valid RI resident?" and gets a citizen record back.
    """

    @staticmethod
    def validate_ssn(ssn: str) -> dict:
        """
        Returns the citizen record dict if found and valid.
        Raises SSNNotFoundError if the SSN doesn't exist in records.
        Raises SSNServiceError for any network/service failure.
        """
        url = f"{settings.SSN_API_BASE_URL}/citizens/validate-ssn/"

        logger.info("Calling SSN validation service | url=%s | ssn ending in %s", url, ssn[-4:])

        try:
            response = requests.post(
                url,
                json={"ssn_no": ssn},
                timeout=settings.SSN_API_TIMEOUT,
            )
        except requests.exceptions.Timeout:
            logger.error("SSN validation service timed out after %ss", settings.SSN_API_TIMEOUT)
            raise SSNServiceError("SSN validation service timed out. Please try again.")
        except requests.exceptions.ConnectionError:
            logger.error("SSN validation service connection failed: %s", url)
            raise SSNServiceError("Could not reach SSN validation service. Is it running?")
        except requests.exceptions.RequestException as e:
            logger.error("SSN validation service request failed: %s", str(e), exc_info=True)
            raise SSNServiceError("SSN validation failed unexpectedly.")

        # 404 = SSN not found in records at all — a well-formed business
        # response from the service, not a system error.
        # IMPORTANT: log the actual response body here too — a 404 from a
        # WRONG URL (routing mismatch) also has status_code 404, but a
        # totally different body shape than a real "citizen not found".
        # Without logging the body we can't tell those two apart.
        if response.status_code == 404:
            logger.info(
                "SSN service returned 404 | url=%s | body=%s",
                url, response.text[:500],
            )
            raise SSNNotFoundError()

        if response.status_code != 200:
            logger.warning(
                "SSN service returned unexpected status: %s | body=%s",
                response.status_code, response.text[:300],
            )
            raise SSNServiceError("SSN validation service returned an error.")

        try:
            data = response.json()
        except ValueError:
            logger.error("SSN service returned invalid JSON: %s", response.text[:300])
            raise SSNServiceError("SSN validation service returned an unreadable response.")

        if not data.get("valid") or "record" not in data:
            # Defensive check: 200 status but unexpected body shape.
            logger.error("SSN service 200 response missing expected shape: %s", data)
            raise SSNServiceError("SSN validation service returned an unexpected response.")

        record = data["record"]
        logger.info(
            "SSN validation success for SSN ending in %s | state=%s",
            ssn[-4:], record.get("state"),
        )
        return record


class ApplicationRegistrationService:
    """
    Orchestrates the AR workflow: validate SSN -> check state -> create Application.
    """

    @staticmethod
    def register(validated_data, created_by_user):
        ssn = validated_data["ssn"]

        # Guard: don't allow duplicate applications for the same SSN
        if Application.objects.filter(ssn=ssn).exists():
            logger.warning("Duplicate application attempt for SSN ending in %s", ssn[-4:])
            raise DuplicateApplicationError()

        record = SSNVerificationService.validate_ssn(ssn)

        citizen_state = (record.get("state") or "").strip().upper()
        required_state = settings.IES_REQUIRED_STATE.strip().upper()

        if citizen_state != required_state:
            logger.info(
                "Application rejected — citizen state '%s' does not match required '%s'. name=%s",
                record.get("state"), settings.IES_REQUIRED_STATE, record.get("name"),
            )
            raise CitizenNotEligibleStateError()

        application = Application.objects.create(
            **validated_data,
            created_by=created_by_user,
        )
        logger.info(
            "Application created successfully. case_num=%s, created_by=%s",
            application.case_num, created_by_user.user_email,
        )
        return application