from rest_framework.response import Response


def success_response(*, data=None, message="Success", status_code=200):
    payload = {
        "message": message,
        "data": data,
    }
    return Response(payload, status=status_code)