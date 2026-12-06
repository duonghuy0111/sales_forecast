from django.contrib.auth.mixins import AccessMixin

from .permissions import has_perm


class RoleRequiredMixin(AccessMixin):
    resource: str = ""
    action: str = "view"

    def dispatch(self, request, *args, **kwargs):
        if not has_perm(request.user, self.resource, self.action):
            return self.handle_no_permission()
        return super().dispatch(request, *args, **kwargs)
