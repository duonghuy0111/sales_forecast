from django.views.generic import ListView

from apps.accounts.mixins import RoleRequiredMixin

from .models import Product


class ProductListView(RoleRequiredMixin, ListView):
    resource = "product"
    action = "view"
    template_name = "products/product_list.html"
    context_object_name = "products"
    paginate_by = 20

    def get_queryset(self):
        return Product.objects.active().select_related("category").order_by("name", "id")
