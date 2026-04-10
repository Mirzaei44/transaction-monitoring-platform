from decimal import Decimal

import pytest
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken

from accounts.models import Account, User
from transactions.models import Transaction


@pytest.mark.django_db
class TestTransactionFlows:
    def setup_method(self):
        self.user = User.objects.create_user(
            username="jpuser",
            email="jpuser@example.com",
            password="StrongPass123!",
        )
        self.other_user = User.objects.create_user(
            username="otheruser",
            email="other@example.com",
            password="StrongPass123!",
        )

        self.account = Account.objects.create(
            user=self.user,
            name="Main Account",
            balance=Decimal("1000.00"),
            currency="GBP",
            is_active=True,
        )

        self.destination_account = Account.objects.create(
            user=self.other_user,
            name="Destination Account",
            balance=Decimal("500.00"),
            currency="GBP",
            is_active=True,
        )

        refresh = RefreshToken.for_user(self.user)
        self.access_token = str(refresh.access_token)

        self.client = APIClient()
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.access_token}")

    def test_deposit_success(self):
        response = self.client.post(
            "/api/transactions/deposit/",
            {
                "account_id": self.account.id,
                "amount": "100.00",
                "reference": "salary",
                "description": "monthly deposit",
            },
            format="json",
        )

        assert response.status_code == 201
        self.account.refresh_from_db()

        assert self.account.balance == Decimal("1100.00")
        assert Transaction.objects.filter(
            account=self.account,
            transaction_type=Transaction.TYPE_DEPOSIT,
        ).exists()

    def test_withdraw_success(self):
        response = self.client.post(
            "/api/transactions/withdraw/",
            {
                "account_id": self.account.id,
                "amount": "200.00",
                "reference": "cash",
                "description": "cash withdrawal",
            },
            format="json",
        )

        assert response.status_code == 201
        self.account.refresh_from_db()

        assert self.account.balance == Decimal("800.00")
        assert Transaction.objects.filter(
            account=self.account,
            transaction_type=Transaction.TYPE_WITHDRAW,
        ).exists()

    def test_withdraw_insufficient_balance(self):
        response = self.client.post(
            "/api/transactions/withdraw/",
            {
                "account_id": self.account.id,
                "amount": "5000.00",
            },
            format="json",
        )

        assert response.status_code == 400
        self.account.refresh_from_db()
        assert self.account.balance == Decimal("1000.00")

    def test_transfer_success(self):
        response = self.client.post(
            "/api/transactions/transfer/",
            {
                "source_account_id": self.account.id,
                "destination_account_id": self.destination_account.id,
                "amount": "300.00",
                "reference": "move-funds",
                "description": "internal transfer",
            },
            format="json",
        )

        assert response.status_code == 201

        self.account.refresh_from_db()
        self.destination_account.refresh_from_db()

        assert self.account.balance == Decimal("700.00")
        assert self.destination_account.balance == Decimal("800.00")

    def test_user_cannot_access_another_users_account(self):
        other_account = Account.objects.create(
            user=self.other_user,
            name="Other Private Account",
            balance=Decimal("999.00"),
            currency="GBP",
            is_active=True,
        )

        response = self.client.post(
            "/api/transactions/deposit/",
            {
                "account_id": other_account.id,
                "amount": "10.00",
            },
            format="json",
        )

        assert response.status_code == 404

    def test_transaction_list_only_returns_user_transactions(self):
        Transaction.objects.create(
            account=self.account,
            transaction_type=Transaction.TYPE_DEPOSIT,
            amount=Decimal("25.00"),
            status=Transaction.STATUS_COMPLETED,
        )
        Transaction.objects.create(
            account=self.destination_account,
            transaction_type=Transaction.TYPE_DEPOSIT,
            amount=Decimal("50.00"),
            status=Transaction.STATUS_COMPLETED,
        )

        response = self.client.get("/api/transactions/")

        assert response.status_code == 200
        assert len(response.json()) == 1
        assert response.json()[0]["account"] == self.account.id