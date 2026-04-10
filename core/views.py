from django.db import connection
from django.core.cache import cache
from rest_framework.response import Response
from rest_framework.views import APIView


class HealthCheckView(APIView):
    authentication_classes = []
    permission_classes = []

    def get(self, request):
        db_ok = True
        cache_ok = True

        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
        except Exception:
            db_ok = False

        try:
            cache.set("health_check", "ok", timeout=5)
            cache.get("health_check")
        except Exception:
            cache_ok = False

        status_value = "ok" if db_ok and cache_ok else "degraded"

        return Response(
            {
                "status": status_value,
                "database": db_ok,
                "cache": cache_ok,
            }
        )