"""
apps/translation/templatetags/translation_tags.py — Template tags for language selector and hreflang.
"""

from django import template
from django.utils.translation import get_language_info
from wagtail.models import Locale, Page

register = template.Library()


@register.simple_tag(takes_context=True)
def get_site_languages(context):
    """
    Returns available languages configured on the site.
    """
    from apps.translation.models import ManagedLanguage

    managed = ManagedLanguage.objects.filter(is_enabled=True).select_related("locale").order_by("sort_order")
    if managed.exists():
        langs = [
            {
                "code": m.locale.language_code,
                "name": m.native_name,
                "is_default": m.is_default,
                "is_rtl": m.is_rtl,
            }
            for m in managed
        ]
        # The default language must always be offered, even if nobody registered it
        default = Locale.get_default().language_code
        if default not in {lang["code"] for lang in langs}:
            info = get_language_info(default)
            langs.insert(
                0,
                {"code": default, "name": info["name_local"], "is_default": True, "is_rtl": info["bidi"]},
            )
        return langs

    # Fallback to DB Locales
    locales = Locale.objects.all()
    results = []
    for loc in locales:
        try:
            info = get_language_info(loc.language_code)
        except KeyError:
            info = {"name_local": loc.get_display_name(), "bidi": False}
        results.append(
            {
                "code": loc.language_code,
                "name": info["name_local"],
                "is_default": loc.language_code == "en",
                "is_rtl": info["bidi"],
            }
        )
    return results


@register.simple_tag(takes_context=True)
def page_alternate_url(context, lang_code: str):
    """
    Returns the URL of the current page in the specified language code,
    or falls back to the homepage in that language or language prefix.
    """
    page = context.get("page")
    request = context.get("request")

    if isinstance(page, Page):
        try:
            target_locale = Locale.objects.get(language_code=lang_code)
            translated = page.get_translation_or_none(target_locale)
            if translated and translated.live:
                return translated.get_url(request=request)
        except Exception:
            pass

    # Non-page views (search, ...): same path in the other language
    if request:
        from django.urls import translate_url

        url = translate_url(request.get_full_path(), lang_code)
        if url:
            return url

    return f"/{lang_code}/"


@register.simple_tag(takes_context=True)
def get_hreflang_tags(context):
    """
    Generates a list of hreflang alternate links for the current page.
    """
    page = context.get("page")
    request = context.get("request")
    if not isinstance(page, Page):
        return []

    tags = []
    try:
        translations = page.get_translations().live()
        # Add current page
        tags.append({
            "lang": page.locale.language_code,
            "url": page.get_full_url(request=request) or page.get_url(request=request),
        })
        for trans in translations:
            tags.append({
                "lang": trans.locale.language_code,
                "url": trans.get_full_url(request=request) or trans.get_url(request=request),
            })
    except Exception:
        pass

    return tags


@register.simple_tag(takes_context=True)
def localized_path(context, path: str) -> str:
    """
    Turn a hardcoded default-language path ("/about/") into the URL of that page in the
    active language, so fixed links do not drop visitors back to the default language.
    Falls back to the path itself when the page is not found or has no live translation.
    """
    request = context.get("request")
    if path == "/":
        return f"{context.get('lang_prefix', '')}/"
    cache = getattr(request, "_localized_paths", None)
    if cache is None and request is not None:
        cache = request._localized_paths = {}
    key = (path, context.get("LANGUAGE_CODE"))
    if cache is not None and key in cache:
        return cache[key]

    url = path
    try:
        from wagtail.models import Site

        page = Site.find_for_request(request).root_page
        for slug in path.strip("/").split("/"):
            page = page.get_children().filter(slug=slug).first()
            if page is None:
                break
        else:
            url = page.localized.url or path
    except Exception:
        pass
    if cache is not None:
        cache[key] = url
    return url
