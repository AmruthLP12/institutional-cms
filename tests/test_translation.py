"""
Tests for Multilingual Content and Translation Management.
"""

import pytest
from wagtail.models import Locale

from apps.news.models import NewsIndexPage
from apps.translation.engine import TranslationEngine
from apps.translation.models import (
    TranslationRecord,
    TranslationWorkflowStatus,
)
from apps.translation.providers.mock import MockTranslationProvider


@pytest.mark.django_db
class TestMultilingualSystem:
    def test_configured_locales_exist(self):
        """Verify en, kn, and hi locales can be registered."""
        Locale.objects.get_or_create(language_code="en")
        Locale.objects.get_or_create(language_code="kn")
        Locale.objects.get_or_create(language_code="hi")
        locales = list(Locale.objects.values_list("language_code", flat=True))
        assert "en" in locales
        assert "kn" in locales
        assert "hi" in locales

    def test_mock_translation_provider(self):
        """Verify MockTranslationProvider dictionary matches and fallbacks."""
        provider = MockTranslationProvider()
        # Exact dictionary lookup
        assert provider.translate_text("Nakashara", "kn") == "ನಕಾಶರ"
        assert provider.translate_text("Nakashara", "hi") == "नकाशरा"
        assert provider.translate_text("Contact", "kn") == "ಸಂಪರ್ಕಿಸಿ"

        # General text prefixing
        translated = provider.translate_text("Sample Title", "kn")
        assert translated == "[ಕನ್ನಡ] Sample Title"

        # HTML wrapping
        html_trans = provider.translate_text("<p>Hello</p>", "hi", is_html=True)
        assert "[हिन्दी]" in html_trans

    def test_translation_engine_creates_draft_translation(self, home_page):
        """Verify TranslationEngine clones page and marks as draft."""
        kn_locale, _ = Locale.objects.get_or_create(language_code="kn")
        engine = TranslationEngine(provider=MockTranslationProvider())
        translated_home = engine.translate_page(home_page, kn_locale, save_draft=True)

        assert translated_home.locale == kn_locale
        assert translated_home.title == "ನಕಾಶರ"
        assert translated_home.live is False  # Must be saved as draft
        assert translated_home.has_unpublished_changes is True

        # Check translation record
        record = TranslationRecord.objects.get(translated_page=translated_home)
        assert record.source_page.id == home_page.id
        assert record.status == TranslationWorkflowStatus.DRAFT
        assert record.provider_used == "mock"

    def test_outdated_freshness_detection(self, home_page):
        """Verify modifying the source page marks translation as outdated."""
        hi_locale, _ = Locale.objects.get_or_create(language_code="hi")
        engine = TranslationEngine(provider=MockTranslationProvider())
        translated_home = engine.translate_page(home_page, hi_locale, save_draft=True)
        record = TranslationRecord.objects.get(translated_page=translated_home)

        # Before modifying source
        assert record.is_outdated() is False

        # Modify source page title
        original_title = home_page.title
        home_page.title = "Nakashara Institute of Advanced Science"
        home_page.save()

        # Reload record to clear any cached source_page instance
        record = TranslationRecord.objects.get(id=record.id)
        # Check freshness
        assert record.is_outdated() is True

        # Restore title
        home_page.title = original_title
        home_page.save()

    def test_language_switcher_rendering(self, client, home_page):
        """Verify language switcher exists on the public page with available options."""
        response = client.get("/")
        assert response.status_code == 200
        content = response.content.decode("utf-8")

        # Utility bar language switcher should be present
        assert "Language" in content or "EN" in content or "ಕನ್ನಡ" in content
        # hreflang tags
        assert 'hreflang="en"' in content

    def test_hreflang_urls_on_base_page(self, home_page):
        """Verify get_hreflang_urls outputs canonical urls for active translations."""
        urls = home_page.get_hreflang_urls()
        assert "en" in urls
        assert len(urls) >= 1


@pytest.mark.django_db
def test_added_locale_appears_in_language_switcher():
    from django.apps import apps
    from wagtail.models import Locale

    from apps.translation.templatetags.translation_tags import get_site_languages

    assert apps.is_installed("wagtail.locales")  # provides Settings -> Locales
    Locale.objects.get_or_create(language_code="ta")
    langs = {lang["code"]: lang for lang in get_site_languages({})}
    assert langs["ta"]["name"] == "தமிழ்"
    Locale.objects.get_or_create(language_code="ur")
    assert {lang["code"]: lang for lang in get_site_languages({})}["ur"]["is_rtl"]


@pytest.mark.django_db
def test_setup_languages_creates_unpublished_drafts_and_is_idempotent(home_page):
    from django.core.management import call_command
    from wagtail.models import Locale, Page

    call_command("setup_languages", languages="hi")
    assert Locale.objects.filter(language_code="hi").exists()
    drafts = Page.objects.filter(locale__language_code="hi")
    assert drafts.exists()
    assert not drafts.filter(live=True).exists()  # editors must review and publish

    # Edit a draft, re-run: the edit must survive
    draft = drafts.first()
    draft.title = "Reviewed title"
    draft.save()
    call_command("setup_languages", languages="hi")
    draft.refresh_from_db()
    assert draft.title == "Reviewed title"
    assert Page.objects.filter(locale__language_code="hi").count() == drafts.count()


@pytest.mark.django_db
class TestTranslationStatusReport:
    def test_effective_status_rules(self):
        from types import SimpleNamespace as NS

        from apps.translation.reports import effective_status

        assert effective_status(None, None) == "missing"
        live = NS(live=True)
        draft = NS(live=False)
        fresh = NS(is_outdated=lambda: False, status="draft")
        stale = NS(is_outdated=lambda: True, status="draft")
        assert effective_status(live, fresh) == "published"
        assert effective_status(draft, fresh) == "draft"
        assert effective_status(live, stale) == "outdated"
        assert (
            effective_status(draft, NS(is_outdated=lambda: False, status="in_review"))
            == "in_review"
        )

    def test_overview_counts_and_view(self, client, admin_user, home_page):
        from django.core.management import call_command

        call_command("setup_languages", languages="hi")
        client.force_login(admin_user)
        resp = client.get("/admin/translation-status/")
        assert resp.status_code == 200
        html = resp.content.decode()
        assert "Translation status" in html
        assert "Draft / unreviewed" in html
        # filter works
        assert (
            client.get("/admin/translation-status/?lang=hi&status=missing").status_code
            == 200
        )

    def test_view_requires_admin_access(self, client, home_page):
        assert client.get("/admin/translation-status/").status_code == 302


@pytest.mark.django_db
class TestTranslationSetStatus:
    def _draft(self, home_page):
        from django.core.management import call_command

        from apps.translation.models import TranslationRecord

        call_command("setup_languages", languages="hi")
        return TranslationRecord.objects.filter(
            translated_page__locale__language_code="hi"
        ).first()

    def test_mark_in_review_and_back(self, client, admin_user, home_page):
        rec = self._draft(home_page)
        client.force_login(admin_user)
        url = f"/admin/translation-status/{rec.translated_page_id}/set/in_review/"
        resp = client.post(url, {"next": "/admin/translation-status/?lang=hi"})
        assert resp.status_code == 302
        assert resp.url == "/admin/translation-status/?lang=hi"
        rec.refresh_from_db()
        assert rec.status == "in_review"
        assert "In review" in client.get("/admin/translation-status/").content.decode()
        client.post(f"/admin/translation-status/{rec.translated_page_id}/set/draft/")
        rec.refresh_from_db()
        assert rec.status == "draft"

    def test_get_rejected_bad_status_and_open_redirect(
        self, client, admin_user, home_page
    ):
        rec = self._draft(home_page)
        client.force_login(admin_user)
        base = f"/admin/translation-status/{rec.translated_page_id}/set/"
        assert client.get(base + "in_review/").status_code == 405
        assert client.post(base + "approved/").status_code == 404
        resp = client.post(base + "in_review/", {"next": "https://evil.example/"})
        assert resp.url == "/admin/translation-status/"

    def test_requires_edit_permission(self, client, home_page, django_user_model):
        rec = self._draft(home_page)
        user = django_user_model.objects.create_user("plain", password="pw")
        client.force_login(user)
        resp = client.post(
            f"/admin/translation-status/{rec.translated_page_id}/set/in_review/"
        )
        assert resp.status_code in (302, 403)  # redirected away from admin or denied
        rec.refresh_from_db()
        assert rec.status == "draft"


@pytest.mark.django_db
class TestLanguageStaysSelected:
    """Switching language must stick while browsing (nav, search, home lists)."""

    def _publish_hindi(self, home_page):
        from django.core.management import call_command
        from wagtail.models import Page

        from apps.site_settings.models import NavMenuItem

        news = NewsIndexPage(title="News", slug="news")
        home_page.add_child(instance=news)
        news.save_revision().publish()
        NavMenuItem.objects.create(label="News", page=news, order=1)
        call_command("setup_languages", languages="hi")
        for p in Page.objects.filter(locale__language_code="hi"):
            p.latest_revision.publish()
        return news

    def test_nav_search_and_home_stay_in_hindi(self, client, home_page):
        news = self._publish_hindi(home_page)
        hi_news = news.get_translation(Locale.objects.get(language_code="hi"))

        html = client.get("/hi/").content.decode()
        assert f'href="{hi_news.url}"' in html  # nav item points at the Hindi page
        assert 'action="/hi/search/"' in html
        assert client.get("/hi/search/?query=x").status_code == 200

        # English home must not list Hindi items and keeps English links
        en_html = client.get("/").content.decode()
        assert 'action="/search/"' in en_html
        assert f'href="{news.url}"' in en_html

    def test_switcher_keeps_search_path(self, client, home_page):
        self._publish_hindi(home_page)
        html = client.get("/hi/search/?query=x").content.decode()
        assert 'href="/search/?query=x"' in html  # back to English, same page

    def test_hero_about_link_follows_language(self, client, home_page):
        from apps.content.models import StandardPage

        about = StandardPage(title="About", slug="about")
        home_page.add_child(instance=about)
        about.save_revision().publish()
        self._publish_hindi(home_page)
        hi_about = about.get_translation(Locale.objects.get(language_code="hi"))

        assert f'href="{hi_about.url}"' in client.get("/hi/").content.decode()
        assert 'href="/about/"' in client.get("/").content.decode()

    def test_localized_path_falls_back_to_plain_path(self, home_page):
        from apps.translation.templatetags.translation_tags import localized_path

        ctx = {"request": None, "lang_prefix": "/hi", "LANGUAGE_CODE": "hi"}
        assert localized_path(ctx, "/nowhere/") == "/nowhere/"
        assert localized_path(ctx, "/") == "/hi/"


@pytest.mark.django_db
def test_fixed_template_links_point_at_seeded_pages(client):
    """Every hardcoded path in the templates must exist after seeding (no dead /legal/ style links)."""
    import re
    from pathlib import Path

    from django.core.management import call_command

    call_command("seed_cms", demo=True, legal=True, navigation=True)
    paths = set()
    for f in Path("templates").rglob("*.html"):
        paths |= set(
            re.findall(r"localized_path '(/[^']+)'", f.read_text(encoding="utf-8"))
        )
    missing = [
        p for p in sorted(paths) if client.get(p, follow=True).status_code != 200
    ]
    assert not missing, f"dead hardcoded links: {missing}"


@pytest.mark.django_db
def test_switcher_always_offers_default_language(home_page):
    from apps.translation.models import LanguageSettings, ManagedLanguage
    from apps.translation.templatetags.translation_tags import get_site_languages

    hi = Locale.objects.create(language_code="hi")
    setting = LanguageSettings.objects.create(site=home_page.get_site())
    ManagedLanguage.objects.create(
        setting=setting, locale=hi, native_name="हिन्दी", is_enabled=True
    )
    codes = [lang["code"] for lang in get_site_languages({})]
    assert codes == ["en", "hi"]


@pytest.mark.django_db
def test_bare_br_is_fixed_so_contact_editor_opens(client, admin_user, home_page):
    from apps.content.models import ContactPage

    page = ContactPage(
        title="Contact",
        slug="contact",
        address_block="<p>A<br>B</p>",
        from_address="a@example.org",
        to_address="b@example.org",
    )
    home_page.add_child(instance=page)
    page.full_clean()
    assert "<br>" not in page.address_block
    page.save()
    client.force_login(admin_user)
    assert client.get(f"/admin/pages/{page.id}/edit/").status_code == 200


@pytest.mark.django_db
def test_accessibility_menu_follows_site_setting(client, home_page):
    from wagtail.models import Site

    from apps.site_settings.models import SiteSettings

    settings_obj = SiteSettings.for_site(Site.objects.get(is_default_site=True))
    assert 'aria-label="Text size and font"' in client.get("/").content.decode()
    settings_obj.show_accessibility_menu = False
    settings_obj.save()
    assert 'aria-label="Text size and font"' not in client.get("/").content.decode()
