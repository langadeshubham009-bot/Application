"""
Custom application-level exceptions.

Why custom exceptions instead of just raising generic Exception/ValueError?
- Each one maps to a specific real-world business failure.
- Our custom_exception_handler (see common/exception_handler.py) catches
  these by type and converts them into consistent, predictable JSON error
  responses with the right HTTP status code.
- Calling code and logs become self-documenting: catching
  SSAVerificationError tells you exactly what went wrong, versus catching
  a bare Exception and guessing.
"""

from rest_framework.exceptions import APIException
from rest_framework import status


class SSNServiceError(APIException):
    """
    Raised when the local SSN validation service is unreachable, times out,
    or returns something we can't parse — i.e. we could not verify the
    SSN at all (a system/network problem, not a business rejection).
    """

    status_code = status.HTTP_502_BAD_GATEWAY
    default_detail = "Unable to verify SSN with SSN validation service. Please try again later."
    default_code = "ssn_service_error"


class SSNNotFoundError(APIException):
    """
    Raised when the SSN service responds 404 — the SSN simply doesn't
    exist in its records at all. Distinct from CitizenNotEligibleStateError,
    where the SSN IS found but the citizen lives outside RI.
    """

    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    default_detail = "SSN not found in federal records."
    default_code = "ssn_not_found"


class CitizenNotEligibleStateError(APIException):
    """
    Raised when the SSN IS found, but the citizen's recorded state
    does not match the required state (e.g. not a Rhode Island resident).
    """

    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    default_detail = "Citizen does not belong to RI state. Application cannot be created."
    default_code = "citizen_not_ri_resident"


class DuplicateApplicationError(APIException):
    """
    Raised when a citizen with this SSN already has an application on file.
    """

    status_code = status.HTTP_409_CONFLICT
    default_detail = "An application already exists for this citizen."
    default_code = "duplicate_application"


class ResourceNotFoundError(APIException):
    """
    Generic 404-style business exception for service-layer lookups
    (e.g. AccountService.unlock_account() given a bad user_id).
    """

    status_code = status.HTTP_404_NOT_FOUND
    default_detail = "Requested resource was not found."
    default_code = "not_found"


class ApplicationNotFoundError(ResourceNotFoundError):
    """
    Specific 404 for 'this case_num does not exist' — used across
    DC/ED/CO/BI modules whenever a request references an Application
    that isn't in IES_APPS.
    """

    default_detail = "No application found for this case_num."
    default_code = "application_not_found"


class FTPUploadError(APIException):
    """
    Raised when the BI payment file fails to upload to the (S)FTP
    server — connection refused, auth failure, timeout, etc.
    """

    status_code = status.HTTP_502_BAD_GATEWAY
    default_detail = "Failed to upload payment file to the bank transfer server."
    default_code = "ftp_upload_failed"


class NoDataCollectedError(APIException):
    """
    Raised when ED tries to determine eligibility for a case that has
    no plan selections / DC data yet — nothing to evaluate against.
    """

    status_code = status.HTTP_404_NOT_FOUND
    default_detail = "No plan selections found for this case. Complete Data Collection first."
    default_code = "no_dc_data"


class AlreadyDeterminedError(APIException):
    """
    Raised when eligibility has already been determined for this case
    and the caller didn't explicitly ask to re-run it (?force=true).
    """

    status_code = status.HTTP_409_CONFLICT
    default_detail = "Eligibility already determined for this case. Pass ?force=true to re-run."
    default_code = "already_determined"


class ApplicationNotFoundError(APIException):
    """Raised when a case_num doesn't match any Application row."""

    status_code = status.HTTP_404_NOT_FOUND
    default_detail = "Application (case_num) not found."
    default_code = "application_not_found"


class DataCollectionIncompleteError(APIException):
    """
    Raised when ED tries to run eligibility for a case that's missing
    required DC data (e.g. no income record, no plan selected yet).
    """

    status_code = status.HTTP_422_UNPROCESSABLE_ENTITY
    default_detail = "Data Collection is incomplete for this case."
    default_code = "dc_incomplete"


class AlreadyDeterminedError(APIException):
    """
    Raised when ED is run again for a case that already has eligibility
    results, without explicitly passing ?force=true to re-run.
    """

    status_code = status.HTTP_409_CONFLICT
    default_detail = "Eligibility has already been determined for this case. Pass force=true to re-run."
    default_code = "already_determined"
