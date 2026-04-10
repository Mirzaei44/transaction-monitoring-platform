from rest_framework import generics

from .models import Account
from .serializers import AccountSerializer


class AccountListView(generics.ListAPIView):
    queryset = Account.objects.select_related("user").all()
    serializer_class = AccountSerializer


class AccountDetailView(generics.RetrieveAPIView):
    queryset = Account.objects.select_related("user").all()
    serializer_class = AccountSerializer