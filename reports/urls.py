from django.urls import path

from .views import AccountSummaryView, RecentTransactionActivityView, TransactionBreakdownView

urlpatterns = [
    path("reports/accounts/<int:account_id>/summary/", AccountSummaryView.as_view(), name="account-summary"),
    path("reports/accounts/<int:account_id>/breakdown/", TransactionBreakdownView.as_view(), name="transaction-breakdown"),
    path("reports/accounts/<int:account_id>/recent-activity/", RecentTransactionActivityView.as_view(), name="recent-activity"),
]