from django.core.cache import cache
from django.db import transaction
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import Account
from .models import Transaction
from .serializers import (
    DepositWithdrawSerializer,
    TransactionSerializer,
    TransferSerializer,
)


class TransactionListView(generics.ListAPIView):
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            Transaction.objects.select_related("account", "account__user")
            .filter(account__user=self.request.user)
        )


class TransactionDetailView(generics.RetrieveAPIView):
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        return (
            Transaction.objects.select_related("account", "account__user")
            .filter(account__user=self.request.user)
        )


class DepositView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        serializer = DepositWithdrawSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        account_id = serializer.validated_data["account_id"]
        amount = serializer.validated_data["amount"]
        reference = serializer.validated_data.get("reference", "")
        description = serializer.validated_data.get("description", "")

        try:
            account = Account.objects.select_for_update().get(
                id=account_id,
                is_active=True,
                user=request.user,
            )
        except Account.DoesNotExist:
            return Response(
                {"detail": "Active account not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        account.balance += amount
        account.save(update_fields=["balance"])

        txn = Transaction.objects.create(
            account=account,
            transaction_type=Transaction.TYPE_DEPOSIT,
            amount=amount,
            status=Transaction.STATUS_COMPLETED,
            reference=reference,
            description=description,
        )

        cache.delete(f"account_summary:{account.id}")

        return Response(
            {
                "message": "Deposit successful",
                "transaction_id": txn.id,
                "new_balance": str(account.balance),
            },
            status=status.HTTP_201_CREATED,
        )


class WithdrawView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        serializer = DepositWithdrawSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        account_id = serializer.validated_data["account_id"]
        amount = serializer.validated_data["amount"]
        reference = serializer.validated_data.get("reference", "")
        description = serializer.validated_data.get("description", "")

        try:
            account = Account.objects.select_for_update().get(
                id=account_id,
                is_active=True,
                user=request.user,
            )
        except Account.DoesNotExist:
            return Response(
                {"detail": "Active account not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if account.balance < amount:
            return Response(
                {"detail": "Insufficient balance."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        account.balance -= amount
        account.save(update_fields=["balance"])

        txn = Transaction.objects.create(
            account=account,
            transaction_type=Transaction.TYPE_WITHDRAW,
            amount=amount,
            status=Transaction.STATUS_COMPLETED,
            reference=reference,
            description=description,
        )

        cache.delete(f"account_summary:{account.id}")

        return Response(
            {
                "message": "Withdrawal successful",
                "transaction_id": txn.id,
                "new_balance": str(account.balance),
            },
            status=status.HTTP_201_CREATED,
        )


class TransferView(APIView):
    permission_classes = [IsAuthenticated]

    @transaction.atomic
    def post(self, request):
        serializer = TransferSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        source_account_id = serializer.validated_data["source_account_id"]
        destination_account_id = serializer.validated_data["destination_account_id"]
        amount = serializer.validated_data["amount"]
        reference = serializer.validated_data.get("reference", "")
        description = serializer.validated_data.get("description", "")

        ordered_ids = sorted([source_account_id, destination_account_id])

        locked_accounts = list(
            Account.objects.select_for_update().filter(
                id__in=ordered_ids,
                is_active=True,
            )
        )

        if len(locked_accounts) != 2:
            return Response(
                {"detail": "One or both accounts do not exist or are inactive."},
                status=status.HTTP_404_NOT_FOUND,
            )

        accounts_by_id = {account.id: account for account in locked_accounts}
        source_account = accounts_by_id[source_account_id]
        destination_account = accounts_by_id[destination_account_id]

        if source_account.user_id != request.user.id:
            return Response(
                {"detail": "Source account not found."},
                status=status.HTTP_404_NOT_FOUND,
            )

        if source_account.balance < amount:
            return Response(
                {"detail": "Insufficient balance in source account."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        source_account.balance -= amount
        destination_account.balance += amount

        source_account.save(update_fields=["balance"])
        destination_account.save(update_fields=["balance"])

        debit_txn = Transaction.objects.create(
            account=source_account,
            transaction_type=Transaction.TYPE_TRANSFER,
            amount=amount,
            status=Transaction.STATUS_COMPLETED,
            reference=reference,
            description=description or f"Transfer to account {destination_account.id}",
        )

        credit_txn = Transaction.objects.create(
            account=destination_account,
            transaction_type=Transaction.TYPE_TRANSFER,
            amount=amount,
            status=Transaction.STATUS_COMPLETED,
            reference=reference,
            description=description or f"Transfer from account {source_account.id}",
        )

        cache.delete(f"account_summary:{source_account.id}")
        cache.delete(f"account_summary:{destination_account.id}")

        return Response(
            {
                "message": "Transfer successful",
                "debit_transaction_id": debit_txn.id,
                "credit_transaction_id": credit_txn.id,
                "source_new_balance": str(source_account.balance),
                "destination_new_balance": str(destination_account.balance),
            },
            status=status.HTTP_201_CREATED,
        )