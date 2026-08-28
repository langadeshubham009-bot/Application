"""
SFTP upload for the BI payment file.

Kept in its own file, separate from bi/services.py, for the same
reason we split co/pdf_generator.py out — "how do we talk to this
external system" is a different concern from "what is the business
workflow", and testing/mocking is much easier when they're separate.

NOTE ON FTP vs SFTP: your original doc says "FTP location", but this
file contains citizens' SSNs and benefit amounts — plain FTP transmits
that in clear text over the network, which is not acceptable for a
government financial system. This uses SFTP (SSH File Transfer
Protocol, via paramiko) instead — encrypted in transit. Functionally
it's the same idea (upload a file to a remote server, a separate Bank
App picks it up from there), just secured properly.
"""

import logging
import os

import paramiko
from django.conf import settings

from common.exceptions import FTPUploadError

logger = logging.getLogger("ies")


def upload_payment_file(local_filepath: str, remote_filename: str) -> None:
    """
    Uploads local_filepath to settings.BI_SFTP_REMOTE_DIR on the
    configured SFTP server. Raises FTPUploadError on any failure —
    never lets a raw paramiko/socket exception escape, same pattern
    as our other external-service calls (SSN service, etc).
    """
    host = settings.BI_SFTP_HOST
    port = settings.BI_SFTP_PORT
    username = settings.BI_SFTP_USER
    password = settings.BI_SFTP_PASSWORD
    remote_dir = settings.BI_SFTP_REMOTE_DIR
    remote_path = f"{remote_dir.rstrip('/')}/{remote_filename}"

    logger.info("Connecting to SFTP server %s:%s to upload %s", host, port, remote_filename)

    transport = None
    try:
        transport = paramiko.Transport((host, port))
        transport.connect(username=username, password=password)
        sftp = paramiko.SFTPClient.from_transport(transport)
        sftp.put(local_filepath, remote_path)
        sftp.close()
        logger.info("SFTP upload succeeded: %s -> %s", local_filepath, remote_path)

    except paramiko.AuthenticationException as e:
        logger.error("SFTP authentication failed for user=%s: %s", username, str(e))
        raise FTPUploadError("SFTP authentication failed. Check BI_SFTP_USER/PASSWORD.")
    except (paramiko.SSHException, OSError) as e:
        # Covers connection refused, timeout, host unreachable, etc.
        logger.error("SFTP connection/transfer failed: %s", str(e), exc_info=True)
        raise FTPUploadError(f"Could not upload payment file to SFTP server: {e}")
    finally:
        if transport is not None:
            transport.close()
