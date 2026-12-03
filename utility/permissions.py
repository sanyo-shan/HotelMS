from rest_framework.permissions import BasePermission
from django.contrib.auth.models import Permission

class IsManager(BasePermission):
    # Create custom permission class

    def has_permission(self, request, view):
        permission = Permission.objects.all()
        print(permission[0].codename)
        print("*****************")
        print(permission)

        return hasattr(request.user, 'user_role') and request.user.user_role.role_name == "MANAGER"
    
class RoleAccess(BasePermission):
    message = "You dont have permission to access this resource."
    ROLES = ['MANAGER', 'ADMIN', 'HELPER']

    def has_permission(self, request, view):
        print(request.user.user_role.role_name)
        return hasattr(request.user, 'user_role') and request.user.user_role.role_name in self.ROLES
    
