"""
Create the default locales and unpublished machine-translated drafts.

Safe to re-run: locales are created once, and pages that already have a
translation are never touched, so reviewed translations are not overwritten.
Drafts stay unpublished: an editor must review and publish each one.
"""

from django.core.management.base import BaseCommand
from wagtail.models import Locale, Page

from apps.translation.engine import TranslationEngine
from apps.translation.providers import get_translation_provider


class Command(BaseCommand):
    help = "Create locales (default: hi, kn) and draft translations of existing pages."

    def add_arguments(self, parser):
        parser.add_argument("--languages", default="hi,kn", help="Comma-separated codes.")
        parser.add_argument("--provider", default="mock", help="'mock' or 'google'.")
        parser.add_argument(
            "--no-translate", action="store_true", help="Only create the locales."
        )

    def handle(self, *args, **options):
        codes = [c.strip() for c in options["languages"].split(",") if c.strip()]
        locales = []
        for code in codes:
            locale, created = Locale.objects.get_or_create(language_code=code)
            locales.append(locale)
            self.stdout.write(f"{'Created' if created else 'Exists'}: {locale.get_display_name()}")

        if options["no_translate"]:
            return

        engine = TranslationEngine(provider=get_translation_provider(options["provider"]))
        default = Locale.get_default()
        sources = Page.objects.filter(locale=default, depth__gte=2).order_by("path")

        for locale in locales:
            made = skipped = failed = 0
            for page in sources:
                specific = page.specific
                if specific.get_translation_or_none(locale):
                    skipped += 1
                    continue
                try:
                    engine.translate_page(specific, locale, save_draft=True)
                    made += 1
                except Exception as exc:
                    failed += 1
                    self.stderr.write(f"  failed {page.title}: {exc}")
            self.stdout.write(
                self.style.SUCCESS(
                    f"{locale.get_display_name()}: {made} drafts, {skipped} already translated, {failed} failed"
                )
            )
