from django.contrib import admin
from django.urls import include, path

from apps.core.views import DashboardView, UserListView

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("apps.accounts.urls")),
    path("users/", UserListView.as_view(), name="user-list"),
    path("", DashboardView.as_view(), name="dashboard"),
]
