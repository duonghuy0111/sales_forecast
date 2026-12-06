from django_filters.views import FilterView

from apps.accounts.mixins import RoleRequiredMixin

from .filters import ProductFilter
from .models import LOW_STOCK_THRESHOLD, Product


class ProductListView(RoleRequiredMixin, FilterView):
    resource = "product"
    action = "view"
    filterset_class = ProductFilter
    template_name = "products/product_list.html"
    context_object_name = "products"
    paginate_by = 20

    def get_queryset(self):
        return Product.objects.active().select_related("category").order_by("sku")

    def get_context_data(self, **kwargs):
        ctx = super().get_context_data(**kwargs)
        ctx["low_stock_threshold"] = LOW_STOCK_THRESHOLD
        return ctx
