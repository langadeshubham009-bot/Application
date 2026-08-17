"""
CO (Correspondence) service layer.

Handles:
1. Finding "pending triggers" — EligibilityDetail rows that don't have
   a Notice yet.
2. Generating a notice PDF + Notice row for each trigger.
3. Running that work in parallel using a thread pool — this is the
   direct Python equivalent of your Java code:

        ExecutorService exService = Executors.newFixedThreadPool(10);
        for (CoTrigger trigger : cotriggers) {
            exService.submit(() -> processTrigger(trigger));
        }

   Python's ThreadPoolExecutor is the same idea: a fixed pool of worker
   threads, each trigger submitted as a unit of work.
"""

import logging
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from django.db import close_old_connections
from django.conf import settings

from ed.models import EligibilityDetail
from .models import Notice
from .pdf_generator import generate_notice_pdf

logger = logging.getLogger("ies")

DEFAULT_THREAD_POOL_SIZE = getattr(settings, "CO_BATCH_THREAD_POOL_SIZE", 10)


class CoBatchService:

    @staticmethod
    def get_pending_triggers():
        """
        A 'trigger' = an ED result that doesn't have a Notice yet.
        select_related pulls the Application in the same query, so each
        thread doesn't need a second DB round-trip just to get the name.
        """
        return (
            EligibilityDetail.objects.filter(notices__isnull=True)
            .select_related("case_num")
            .order_by("created_date")
        )

    @staticmethod
    def pending_count():
        return CoBatchService.get_pending_triggers().count()

    @staticmethod
    def process_trigger(eligibility_detail):
        """
        Does the work for ONE trigger: generate PDF, create Notice row.
        This is what each thread runs — equivalent to your Java
        processTrigger(trigger) method.

        IMPORTANT: Django DB connections are opened per-thread. A
        connection created on the main thread cannot be safely reused
        by a worker thread. close_old_connections() at the start of
        each thread's work forces Django to open a fresh connection
        for THIS thread instead of reusing/corrupting another thread's
        connection. Skipping this is the #1 cause of random
        "connection already closed" errors when combining Django ORM
        with ThreadPoolExecutor.
        """
        close_old_connections()

        try:
            application = eligibility_detail.case_num
            pdf_url = generate_notice_pdf(application, eligibility_detail)

            notice = Notice.objects.create(
                case_num=application,
                ed_trace=eligibility_detail,
                co_pdf_url=pdf_url,
                notice_status=Notice.STATUS_HANDLED,
            )
            logger.info(
                "Notice generated. case_num=%s plan=%s notice_id=%s",
                application.case_num, eligibility_detail.plan_name, notice.notice_id,
            )
            return {"success": True, "ed_trace_id": eligibility_detail.ed_trace_id}

        except Exception as e:
            # A single bad trigger must not kill the whole batch — log
            # it and let the batch continue with the remaining triggers.
            logger.error(
                "Failed to process trigger ed_trace_id=%s: %s",
                eligibility_detail.ed_trace_id, str(e), exc_info=True,
            )
            return {"success": False, "ed_trace_id": eligibility_detail.ed_trace_id, "error": str(e)}

        finally:
            close_old_connections()

    @staticmethod
    def run_batch(thread_pool_size=None):
        """
        Runs the full batch: fetch all pending triggers, process them
        in parallel across a fixed thread pool, return a summary.
        """
        pool_size = thread_pool_size or DEFAULT_THREAD_POOL_SIZE
        triggers = list(CoBatchService.get_pending_triggers())

        if not triggers:
            logger.info("CO batch run: no pending triggers.")
            return {"total": 0, "succeeded": 0, "failed": 0, "duration_seconds": 0}

        logger.info("CO batch starting. pending_triggers=%s thread_pool_size=%s", len(triggers), pool_size)
        start = time.monotonic()

        succeeded = 0
        failed = 0

        with ThreadPoolExecutor(max_workers=pool_size) as executor:
            futures = [executor.submit(CoBatchService.process_trigger, t) for t in triggers]
            for future in as_completed(futures):
                result = future.result()
                if result["success"]:
                    succeeded += 1
                else:
                    failed += 1

        duration = round(time.monotonic() - start, 2)
        logger.info(
            "CO batch complete. total=%s succeeded=%s failed=%s duration_seconds=%s",
            len(triggers), succeeded, failed, duration,
        )
        return {
            "total": len(triggers),
            "succeeded": succeeded,
            "failed": failed,
            "duration_seconds": duration,
        }