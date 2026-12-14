"""
Nakashara CMS — URL Configuration
"""

from django.conf import settings
from django.conf.urls.i18n import i18n_patterns
from django.contrib import admin
from django.urls import include, path
from django.views.generic import TemplateView
from wagtail import urls as wagtail_urls
from wagtail.admin import urls as wagtailadmin_urls
from wagtail.contrib.sitemaps.views import sitemap
from wagtail.documents import urls as wagtaildocs_urls

from apps.core.views import custom_404, custom_500
from apps.search import views as search_views

urlpatterns = [
    # Django admin (kept for superuser access, but Wagtail admin is primary)
    path("django-admin/", admin.site.urls),
    # Wagtail admin
    path("admin/", include(wagtailadmin_urls)),
    # Wagtail documents
    path("documents/", include(wagtaildocs_urls)),
    # Sitemap
    path("sitemap.xml", sitemap, name="sitemap"),
    # robots.txt
    path(
        "robots.txt",
        TemplateView.as_view(template_name="robots.txt", content_type="text/plain"),
        name="robots_txt",
    ),
]


# Development-only additions (media files, error page previews)
if settings.DEBUG:
    from django.conf.urls.static import static

    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += [
        path("test-404/", custom_404, name="test_404"),
        path("test-500/", custom_500, name="test_500"),
    ]

# Wagtail pages with i18n prefix support
urlpatterns += i18n_patterns(
    # Site search lives under the language prefix so switching language keeps you on it
    path("search/", search_views.search, name="search"),
    path("", include(wagtail_urls)),
    prefix_default_language=False,
)

# Custom error handlers for production and 404/500 exception handling
handler404 = "apps.core.views.custom_404"
handler500 = "apps.core.views.custom_500"
