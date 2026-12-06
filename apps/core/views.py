from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import ListView, TemplateView

from apps.accounts.mixins import RoleRequiredMixin
from apps.accounts.models import User


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = "dashboard.html"


class UserListView(RoleRequiredMixin, ListView):
    model = User
    template_name = "accounts/user_list.html"
    context_object_name = "users"
    ordering = ("email",)

    resource = "user"
    action = "view"
