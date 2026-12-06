from django import template

from apps.accounts.permissions import has_perm

register = template.Library()


@register.simple_tag(takes_context=True)
def can(context, resource, action="view"):
    return has_perm(context["request"].user, resource, action)
