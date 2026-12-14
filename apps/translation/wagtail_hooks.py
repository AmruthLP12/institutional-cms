"""
apps/translation/wagtail_hooks.py — Wagtail admin hooks for translation workflows and reporting.
"""

from django.http import HttpResponseRedirect
from django.shortcuts import get_object_or_404
from django.urls import path, reverse
from wagtail import hooks
from wagtail.admin import messages
from wagtail.admin.widgets.button import ListingButton
from wagtail.models import Locale, Page

from apps.translation.engine import TranslationEngine


@hooks.register("register_page_listing_more_buttons")
def add_translate_page_button(page, user, next_url=None):
    """
    Add a button to page listings permitting quick machine-translation into configured target languages.
    """
    if not page.is_root():
        # Look up locales other than the page's current locale
        target_locales = Locale.objects.exclude(id=page.locale_id)
        for loc in target_locales:
            url = reverse("translate_page", args=[page.id, loc.language_code])
            yield ListingButton(
                f"Translate ({loc.language_code.upper()})",
                url,
                priority=60,
                attrs={"title": f"Create machine-translated draft in {loc.get_display_name()}"},
            )


def translate_page_admin_view(request, page_id, lang_code):
    """
    Admin view handling one-click translation request for a page into lang_code.
    """
    page = get_object_or_404(Page, id=page_id).specific
    target_locale = get_object_or_404(Locale, language_code=lang_code)

    engine = TranslationEngine()
    try:
        translated_page = engine.translate_page(page, target_locale, save_draft=True)
        messages.success(
            request,
            f"Draft translation created for '{translated_page.title}' in {target_locale.get_display_name()}. It is saved as an unreviewed draft.",
        )
        return HttpResponseRedirect(reverse("wagtailadmin_pages:edit", args=[translated_page.id]))
    except Exception as e:
        messages.error(request, f"Translation failed: {e}")
        return HttpResponseRedirect(reverse("wagtailadmin_explore", args=[page.get_parent().id]))


@hooks.register("register_admin_urls")
def register_translation_admin_urls():
    return [
        path(
            "pages/<int:page_id>/translate/<str:lang_code>/",
            translate_page_admin_view,
            name="translate_page",
        ),
    ]


def translation_status_view(request):
    from django.template.response import TemplateResponse

    from apps.translation.reports import STATUS_LABELS, build_overview

    lang = request.GET.get("lang", "")
    status = request.GET.get("status", "")
    summary, rows = build_overview(lang, status)
    return TemplateResponse(
        request,
        "translation/admin/status_report.html",
        {
            "summary": summary,
            "rows": rows,
            "lang": lang,
            "status": status or "attention",
            "status_choices": list(STATUS_LABELS.items()),
            "page_title": "Translation status",
        },
    )


@hooks.register("register_admin_urls")
def register_translation_status_url():
    return [path("translation-status/", translation_status_view, name="translation_status")]


@hooks.register("register_reports_menu_item")
def register_translation_status_menu_item():
    from wagtail.admin.menu import MenuItem

    return MenuItem(
        "Translation status",
        reverse("translation_status"),
        icon_name="globe",
        order=900,
    )


def translation_set_status_view(request, page_id, status):
    """POST-only: move a translation between 'draft' and 'in_review'."""
    from django.core.exceptions import PermissionDenied
    from django.http import Http404, HttpResponseNotAllowed
    from django.utils.http import url_has_allowed_host_and_scheme

    from apps.translation.models import TranslationRecord, TranslationWorkflowStatus

    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])
    allowed = {
        "in_review": TranslationWorkflowStatus.IN_REVIEW,
        "draft": TranslationWorkflowStatus.DRAFT,
    }
    if status not in allowed:
        raise Http404
    page = get_object_or_404(Page, id=page_id)
    if not page.permissions_for_user(request.user).can_edit():
        raise PermissionDenied
    record = get_object_or_404(TranslationRecord, translated_page=page)
    record.status = allowed[status]
    record.save(update_fields=["status"])
    messages.success(
        request, f"'{page.title}' marked as {record.get_status_display().lower()}."
    )
    nxt = request.POST.get("next", "")
    if not url_has_allowed_host_and_scheme(nxt, {request.get_host()}):
        nxt = reverse("translation_status")
    return HttpResponseRedirect(nxt)


@hooks.register("register_admin_urls")
def register_translation_set_status_url():
    return [
        path(
            "translation-status/<int:page_id>/set/<str:status>/",
            translation_set_status_view,
            name="translation_set_status",
        )
    ]
