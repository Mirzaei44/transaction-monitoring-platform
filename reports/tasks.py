from django.db.models import Avg, Count, Sum
from django.utils import timezone

from celery import shared_task

from accounts.models import Account
from transactions.models import Transaction
from .models import AccountReport


@shared_task
def generate_account_report(report_id: int):
    report = AccountReport.objects.get(id=report_id)

    try:
        account = report.account

        summary = Transaction.objects.filter(account=account).aggregate(
            total_transactions=Count("id"),
            total_amount=Sum("amount"),
            average_amount=Avg("amount"),
        )

        breakdown = list(
            Transaction.objects.filter(account=account)
            .values("transaction_type")
            .annotate(
                count=Count("id"),
                total_amount=Sum("amount"),
            )
            .order_by("transaction_type")
        )

        payload = {
            "account_id": account.id,
            "account_name": account.name,
            "currency": account.currency,
            "current_balance": str(account.balance),
            "summary": {
                "total_transactions": summary["total_transactions"] or 0,
                "total_amount": str(summary["total_amount"] or 0),
                "average_amount": str(summary["average_amount"] or 0),
            },
            "breakdown": [
                {
                    "transaction_type": row["transaction_type"],
                    "count": row["count"],
                    "total_amount": str(row["total_amount"] or 0),
                }
                for row in breakdown
            ],
        }

        report.status = AccountReport.STATUS_COMPLETED
        report.payload = payload
        report.completed_at = timezone.now()
        report.error_message = ""
        report.save(update_fields=["status", "payload", "completed_at", "error_message"])

        return payload

    except Exception as exc:
        report.status = AccountReport.STATUS_FAILED
        report.error_message = str(exc)
        report.completed_at = timezone.now()
        report.save(update_fields=["status", "error_message", "completed_at"])
        raise