from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from apps.site_settings.themes import render_theme_css

OUT = Path(settings.BASE_DIR) / "theme/static_src/src/themes.generated.css"


class Command(BaseCommand):
    help = "Regenerate theme CSS variables from apps/site_settings/themes.py"

    def handle(self, *args, **opts):
        OUT.write_text(render_theme_css(), encoding="utf-8")
        self.stdout.write(f"Wrote {OUT}")
