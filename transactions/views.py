from django.core.cache import cache
from django.db import transaction
from rest_framework import generics, status
from rest_framework.permissions import IsAuthenticated
from rest_framework.views import APIView
from drf_spectacular.utils import extend_schema
from accounts.models import Account
from core.exceptions import BusinessRuleException, ResourceNotFoundException
from core.responses import success_response
from .models import Transaction
from .serializers import (
    DepositWithdrawSerializer,
    TransactionSerializer,
    TransferSerializer,
)
import logging

logger = logging.getLogger("transactions")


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

    @extend_schema(
        request={
            "application/json": {
                "type": "object",
                "properties": {
                    "account_id": {"type": "integer", "example": 1},
                    "amount": {"type": "string", "example": "100.00"},
                    "reference": {"type": "string", "example": "salary-topup"},
                    "description": {"type": "string", "example": "monthly deposit"},
                },
                "required": ["account_id", "amount"],
            }
        }
    )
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
        except Account.DoesNotExist as exc:
            raise ResourceNotFoundException("Active account not found.") from exc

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
        logger.info(
            f"Deposit | user={request.user.id} | account={account.id} | amount={amount}"
        )
        return success_response(
            data={
                "transaction_id": txn.id,
                "new_balance": str(account.balance),
            },
            message="Deposit successful",
            status_code=status.HTTP_201_CREATED,
        )
        
        
class WithdrawView(APIView):
    permission_classes = [IsAuthenticated]
    @extend_schema(
    request={
        "application/json": {
            "type": "object",
            "properties": {
                "account_id": {"type": "integer", "example": 1},
                "amount": {"type": "string", "example": "50.00"},
                "reference": {"type": "string"},
                "description": {"type": "string"},
            },
            "required": ["account_id", "amount"],
        }
    }
)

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
        except Account.DoesNotExist as exc:
            raise ResourceNotFoundException("Active account not found.") from exc

        if account.balance < amount:
            raise BusinessRuleException("Insufficient balance.")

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
        logger.warning(
            f"Failed withdrawal attempt | user={request.user.id} | account={account_id}"
        )
        return success_response(
            data={
                "transaction_id": txn.id,
                "new_balance": str(account.balance),
            },
            message="Withdrawal successful",
            status_code=status.HTTP_201_CREATED,
        )


class TransferView(APIView):
    permission_classes = [IsAuthenticated]
    
    @extend_schema(
    request={
        "application/json": {
            "type": "object",
            "properties": {
                "source_account_id": {"type": "integer", "example": 1},
                "destination_account_id": {"type": "integer", "example": 2},
                "amount": {"type": "string", "example": "50.00"},
                "reference": {"type": "string", "example": "internal-transfer"},
                "description": {"type": "string", "example": "moving funds"},
            },
            "required": ["source_account_id", "destination_account_id", "amount"],
        }
    }
)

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
            raise ResourceNotFoundException(
                "One or both accounts do not exist or are inactive."
            )

        accounts_by_id = {account.id: account for account in locked_accounts}
        source_account = accounts_by_id[source_account_id]
        destination_account = accounts_by_id[destination_account_id]

        if source_account.user_id != request.user.id:
            raise ResourceNotFoundException("Source account not found.")

        if source_account.balance < amount:
            raise BusinessRuleException("Insufficient balance in source account.")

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
        logger.info(
            f"Transfer | user={request.user.id} | from={source_account.id} | to={destination_account.id} | amount={amount}"
        )
        return success_response(
            data={
                "debit_transaction_id": debit_txn.id,
                "credit_transaction_id": credit_txn.id,
                "source_new_balance": str(source_account.balance),
                "destination_new_balance": str(destination_account.balance),
            },
            message="Transfer successful",
            status_code=status.HTTP_201_CREATED,
        )