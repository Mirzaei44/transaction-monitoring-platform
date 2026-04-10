from django.urls import path

from .views import DepositView, TransactionDetailView, TransactionListView, TransferView, WithdrawView

urlpatterns = [
    path("transactions/", TransactionListView.as_view(), name="transaction-list"),
    path("transactions/<int:pk>/", TransactionDetailView.as_view(), name="transaction-detail"),
    path("transactions/deposit/", DepositView.as_view(), name="deposit"),
    path("transactions/withdraw/", WithdrawView.as_view(), name="withdraw"),
    path("transactions/transfer/", TransferView.as_view(), name="transfer"),
]