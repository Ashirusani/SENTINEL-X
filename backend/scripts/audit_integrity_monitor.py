
import logging
import sys
from pathlib import Path
from datetime import datetime, timezone

BACKEND_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_DIR))

from app.core.database import SessionLocal
from app.core.audit_integrity import verify_audit_chain
from app.core.external_alert import send_external_alert


PROJECT_DIR = BACKEND_DIR.parent
LOG_DIR = PROJECT_DIR / "logs"

FAILURE_FILE = LOG_DIR / "AUDIT_INTEGRITY_FAILURE.txt"
ALERT_SENT_FILE = LOG_DIR / "AUDIT_INTEGRITY_EXTERNAL_ALERT_SENT"

LOG_DIR.mkdir(parents=True, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
)

logger = logging.getLogger("sentinelx.audit_monitor")


def run_integrity_monitor():
    db = SessionLocal()

    try:
        logger.info("Starting SENTINEL-X audit integrity monitoring")

        result = verify_audit_chain(db)

        report = {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "records_checked": result["records_checked"],
            "integrity_errors": result["integrity_errors"],
            "verified": result["verified"],
            "first_failure": result["first_failure"],
        }

        logger.info("Audit integrity report: %s", report)

        if not result["verified"]:

            warning = (
                "SENTINEL-X SECURITY WARNING\n"
                "AUDIT INTEGRITY VERIFICATION FAILED\n\n"
                f"Timestamp: {report['timestamp']}\n"
                f"Records checked: {report['records_checked']}\n"
                f"Integrity errors: {report['integrity_errors']}\n"
                f"First failure: {report['first_failure']}\n"
            )

            FAILURE_FILE.write_text(warning, encoding="utf-8")

            logger.critical("AUDIT INTEGRITY FAILURE DETECTED")
            logger.critical("Local warning saved: %s", FAILURE_FILE)

            # Send one external alert for an ongoing failure.
            # Retry automatically on later runs if delivery fails.
            if not ALERT_SENT_FILE.exists():
                try:
                    send_external_alert({
                        "event": "AUDIT_INTEGRITY_FAILURE",
                        "severity": "CRITICAL",
                        "message": "SENTINEL-X audit-chain verification failed",
                        "source": "audit_integrity_monitor",
                        "timestamp": report["timestamp"],
                        "records_checked": report["records_checked"],
                        "integrity_errors": report["integrity_errors"],
                        "first_failure": report["first_failure"],
                        "verified": False,
                    })

                    ALERT_SENT_FILE.write_text(
                        report["timestamp"],
                        encoding="utf-8",
                    )

                    logger.critical(
                        "External integrity-failure alert delivered"
                    )

                except Exception:
                    logger.exception(
                        "External alert delivery failed; "
                        "will retry on the next monitoring run"
                    )

            print(warning)
            return 1

        # Notify Windows when a previously reported failure is recovered.
        if ALERT_SENT_FILE.exists():
            try:
                send_external_alert({
                    "event": "AUDIT_INTEGRITY_RECOVERED",
                    "severity": "INFO",
                    "message": "SENTINEL-X audit-chain verification has recovered",
                    "source": "audit_integrity_monitor",
                    "timestamp": report["timestamp"],
                    "records_checked": report["records_checked"],
                    "integrity_errors": 0,
                    "verified": True,
                })

                ALERT_SENT_FILE.unlink()

                logger.info("External recovery notification delivered")

            except Exception:
                logger.exception(
                    "Recovery notification failed; "
                    "will retry on the next monitoring run"
                )

        if FAILURE_FILE.exists():
            FAILURE_FILE.unlink()
            logger.info("Previous local integrity warning cleared")

        logger.info(
            "AUDIT CHAIN VERIFIED: %s records checked",
            result["records_checked"],
        )

        print("SENTINEL-X AUDIT MONITOR")
        print("Records checked:", result["records_checked"])
        print("Integrity errors:", result["integrity_errors"])
        print("Verified:", result["verified"])
        print("First failure:", result["first_failure"])

        return 0

    except Exception:
        logger.exception("Audit integrity monitoring could not complete")
        return 2

    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(run_integrity_monitor())
