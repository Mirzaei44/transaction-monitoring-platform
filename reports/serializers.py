from rest_framework import serializers
from .models import AccountReport

class AccountSummarySerializer(serializers.Serializer):
    account_id = serializers.IntegerField()
    account_name = serializers.CharField()
    currency = serializers.CharField()
    current_balance = serializers.DecimalField(max_digits=14, decimal_places=2)
    total_transactions = serializers.IntegerField()
    total_amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    average_amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    completed_transactions = serializers.IntegerField()
    failed_transactions = serializers.IntegerField()


class TransactionBreakdownItemSerializer(serializers.Serializer):
    transaction_type = serializers.CharField()
    count = serializers.IntegerField()
    total_amount = serializers.DecimalField(max_digits=14, decimal_places=2)


class RecentTransactionItemSerializer(serializers.Serializer):
    id = serializers.IntegerField()
    transaction_type = serializers.CharField()
    amount = serializers.DecimalField(max_digits=14, decimal_places=2)
    status = serializers.CharField()
    reference = serializers.CharField()
    created_at = serializers.DateTimeField()
    
    
    
class AccountReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = AccountReport
        fields = [
            "id",
            "account",
            "task_id",
            "status",
            "payload",
            "error_message",
            "created_at",
            "completed_at",
        ]