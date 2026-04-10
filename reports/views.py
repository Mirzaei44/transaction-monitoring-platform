from django.core.cache import cache
from django.db.models import Avg, Count, Sum
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import Account
from transactions.models import Transaction
from .models import AccountReport
from .serializers import AccountReportSerializer
from .tasks import generate_account_report


class AccountSummaryView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, account_id):
        cache_key = f"account_summary:{account_id}"
        cached_data = cache.get(cache_key)

        if cached_data:
            return Response(
                {
                    "message": "Account summary retrieved from cache",
                    "data": cached_data,
                },
                status=status.HTTP_200_OK,
            )

        try:
            account = Account.objects.get(
                id=account_id,
                is_active=True,
                user=request.user,
            )
        except Account.DoesNotExist:
            return Response(
                {"detail": "Active account not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        summary = Transaction.objects.filter(account=account).aggregate(
            total_transactions=Count("id"),
            total_amount=Sum("amount"),
            average_amount=Avg("amount"),
        )

        completed_count = Transaction.objects.filter(
            account=account,
            status=Transaction.STATUS_COMPLETED,
        ).count()

        failed_count = Transaction.objects.filter(
            account=account,
            status=Transaction.STATUS_FAILED,
        ).count()

        data = {
            "account_id": account.id,
            "account_name": account.name,
            "currency": account.currency,
            "current_balance": account.balance,
            "total_transactions": summary["total_transactions"] or 0,
            "total_amount": summary["total_amount"] or 0,
            "average_amount": summary["average_amount"] or 0,
            "completed_transactions": completed_count,
            "failed_transactions": failed_count,
        }

        cache.set(cache_key, data, timeout=60)

        return Response(
            {
                "message": "Account summary retrieved successfully",
                "data": data,
            },
            status=status.HTTP_200_OK,
        )


class TransactionBreakdownView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, account_id):
        try:
            account = Account.objects.get(
                id=account_id,
                is_active=True,
                user=request.user,
            )
        except Account.DoesNotExist:
            return Response(
                {"detail": "Active account not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        breakdown = (
            Transaction.objects.filter(account=account)
            .values("transaction_type")
            .annotate(
                total=Count("id"),
                total_amount=Sum("amount"),
            )
            .order_by("transaction_type")
        )

        data = [
            {
                "transaction_type": row["transaction_type"],
                "count": row["total"],
                "total_amount": row["total_amount"] or 0,
            }
            for row in breakdown
        ]

        return Response(
            {
                "message": "Transaction breakdown retrieved successfully",
                "data": {
                    "account_id": account.id,
                    "breakdown": data,
                },
            },
            status=status.HTTP_200_OK,
        )


class RecentTransactionActivityView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, account_id):
        try:
            account = Account.objects.get(
                id=account_id,
                is_active=True,
                user=request.user,
            )
        except Account.DoesNotExist:
            return Response(
                {"detail": "Active account not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        recent_transactions = (
            Transaction.objects.filter(account=account)
            .order_by("-created_at")[:10]
        )

        data = [
            {
                "id": txn.id,
                "transaction_type": txn.transaction_type,
                "amount": txn.amount,
                "status": txn.status,
                "reference": txn.reference,
                "created_at": txn.created_at,
            }
            for txn in recent_transactions
        ]

        return Response(
            {
                "message": "Recent transaction activity retrieved successfully",
                "data": {
                    "account_id": account.id,
                    "recent_transactions": data,
                },
            },
            status=status.HTTP_200_OK,
        )


class GenerateAccountReportView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, account_id):
        try:
            account = Account.objects.get(
                id=account_id,
                is_active=True,
                user=request.user,
            )
        except Account.DoesNotExist:
            return Response(
                {"detail": "Active account not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        report = AccountReport.objects.create(
            account=account,
            status=AccountReport.STATUS_PENDING,
        )

        task = generate_account_report.delay(report.id)

        report.task_id = task.id
        report.save(update_fields=["task_id"])

        return Response(
            {
                "message": "Report generation started",
                "data": {
                    "report_id": report.id,
                    "task_id": task.id,
                    "account_id": account_id,
                    "status": report.status,
                },
            },
            status=status.HTTP_202_ACCEPTED,
        )


class AccountReportDetailView(generics.RetrieveAPIView):
    serializer_class = AccountReportSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return AccountReport.objects.select_related("account").filter(
            account__user=self.request.user
        )