from django import template
from django.urls import reverse
from wagtail.models import Page

register = template.Library()


@register.inclusion_tag("includes/staff_bar.html", takes_context=True)
def staff_bar(context):
    """Edit / Add buttons for staff, driven by Wagtail page permissions."""
    request, page = context.get("request"), context.get("page")
    user = getattr(request, "user", None)
    if not (
        user
        and user.is_authenticated
        and user.has_perm("wagtailadmin.access_admin")
        and isinstance(page, Page)
    ):
        return {}

    perms = page.permissions_for_user(user)
    add_links = []
    if perms.can_add_subpage():
        for model in page.specific_class.allowed_subpage_models():
            if model.can_create_at(page) and perms.can_add_subpage():
                add_links.append(
                    {
                        "label": model._meta.verbose_name.title(),
                        "url": reverse(
                            "wagtailadmin_pages:add",
                            args=[model._meta.app_label, model._meta.model_name, page.pk],
                        ),
                    }
                )
    edit_url = (
        reverse("wagtailadmin_pages:edit", args=[page.pk]) if perms.can_edit() else ""
    )
    if not (edit_url or add_links):
        return {}
    return {
        "edit_url": edit_url,
        "add_links": add_links,
        "explore_url": reverse("wagtailadmin_explore", args=[page.pk]),
    }
