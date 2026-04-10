from django.shortcuts import render

# Create your views here.
from django.db import transaction
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from accounts.models import Account
from .models import Transaction
from .serializers import DepositWithdrawSerializer, TransactionSerializer


class TransactionListView(generics.ListAPIView):
    queryset = Transaction.objects.select_related("account", "account__user").all()
    serializer_class = TransactionSerializer


class TransactionDetailView(generics.RetrieveAPIView):
    queryset = Transaction.objects.select_related("account", "account__user").all()
    serializer_class = TransactionSerializer


class DepositView(APIView):
    @transaction.atomic
    def post(self, request):
        serializer = DepositWithdrawSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        account_id = serializer.validated_data["account_id"]
        amount = serializer.validated_data["amount"]
        reference = serializer.validated_data.get("reference", "")
        description = serializer.validated_data.get("description", "")

        try:
            account = Account.objects.select_for_update().get(id=account_id, is_active=True)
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

        return Response(
            {
                "message": "Deposit successful",
                "transaction_id": txn.id,
                "new_balance": str(account.balance),
            },
            status=status.HTTP_201_CREATED,
        )


class WithdrawView(APIView):
    @transaction.atomic
    def post(self, request):
        serializer = DepositWithdrawSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        account_id = serializer.validated_data["account_id"]
        amount = serializer.validated_data["amount"]
        reference = serializer.validated_data.get("reference", "")
        description = serializer.validated_data.get("description", "")

        try:
            account = Account.objects.select_for_update().get(id=account_id, is_active=True)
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

        return Response(
            {
                "message": "Withdrawal successful",
                "transaction_id": txn.id,
                "new_balance": str(account.balance),
            },
            status=status.HTTP_201_CREATED,
        )