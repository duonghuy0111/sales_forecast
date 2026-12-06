import django_filters
from django import forms
from django.db.models import Q

from .models import LOW_STOCK_THRESHOLD, Category, Product

STOCK_CHOICES = [("out", "Hết hàng"), ("low", "Sắp hết"), ("in", "Còn hàng")]


class ProductFilter(django_filters.FilterSet):
    q = django_filters.CharFilter(
        method="filter_q",
        widget=forms.TextInput(attrs={"class": "form-control", "placeholder": "Tên hoặc SKU"}),
    )
    category = django_filters.ModelChoiceFilter(
        queryset=Category.objects.all(),
        empty_label="Tất cả nhóm",
        widget=forms.Select(attrs={"class": "form-select"}),
    )
    stock = django_filters.ChoiceFilter(
        choices=STOCK_CHOICES,
        method="filter_stock",
        empty_label="Mọi mức tồn kho",
        widget=forms.Select(attrs={"class": "form-select"}),
    )

    class Meta:
        model = Product
        fields = []

    def filter_q(self, queryset, name, value):
        return queryset.filter(Q(name__icontains=value) | Q(sku__icontains=value))

    def filter_stock(self, queryset, name, value):
        if value == "out":
            return queryset.filter(stock_qty=0)
        if value == "low":
            return queryset.filter(stock_qty__gt=0, stock_qty__lt=LOW_STOCK_THRESHOLD)
        return queryset.filter(stock_qty__gte=LOW_STOCK_THRESHOLD)
