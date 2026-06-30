from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView


class IsAdminUserOrReadOnly(BasePermission):
    def has_permission(self, request:Request, view:APIView):
        if request.method.lower() == "get":
            return True

        if not request.user.is_staff:
            return False

        return True
