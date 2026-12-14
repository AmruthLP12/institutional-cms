"""Translation status overview: which pages are missing, draft, outdated or published per language."""

from collections import Counter

from wagtail.models import Locale, Page

from apps.translation.models import TranslationWorkflowStatus

STATUS_LABELS = {
    "missing": "Not translated",
    "draft": "Draft / unreviewed",
    "in_review": "In review",
    "outdated": "Source changed",
    "published": "Published",
}
# Order shown in the summary; everything except "published" needs attention.
STATUS_ORDER = list(STATUS_LABELS)


def effective_status(translated, record) -> str:
    """Status an editor cares about, computed from live data rather than the stored flag."""
    if translated is None:
        return "missing"
    # ponytail: is_outdated loads the specific source page; fine for hundreds of pages
    if record and record.is_outdated():
        return "outdated"
    if translated.live:
        return "published"
    if record and record.status == TranslationWorkflowStatus.IN_REVIEW:
        return "in_review"
    return "draft"


def build_overview(lang: str = "", status: str = ""):
    """Return (summary per locale, rows needing/matching attention)."""
    default = Locale.get_default()
    sources = list(Page.objects.filter(locale=default, depth__gte=2).order_by("path"))
    summary, rows = [], []

    for locale in Locale.objects.exclude(pk=default.pk).order_by("language_code"):
        translated = {
            p.translation_key: p
            for p in Page.objects.filter(locale=locale, depth__gte=2).select_related(
                "translation_record"
            )
        }
        counts = Counter()
        for source in sources:
            page = translated.get(source.translation_key)
            record = getattr(page, "translation_record", None) if page else None
            state = effective_status(page, record)
            counts[state] += 1
            wanted = status or "attention"
            if lang and lang != locale.language_code:
                continue
            if wanted == "attention" and state == "published":
                continue
            if wanted not in ("attention", "all") and wanted != state:
                continue
            rows.append(
                {
                    "locale": locale,
                    "source": source,
                    "translated": page,
                    "state": state,
                    "label": STATUS_LABELS[state],
                    "provider": record.provider_used if record else "",
                    "when": record.last_translated_at if record else None,
                }
            )
        summary.append(
            {
                "locale": locale,
                "total": len(sources),
                "counts": [(k, STATUS_LABELS[k], counts[k]) for k in STATUS_ORDER],
                "percent": round(100 * counts["published"] / len(sources)) if sources else 0,
            }
        )
    return summary, rows
