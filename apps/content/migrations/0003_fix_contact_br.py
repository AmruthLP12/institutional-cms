import json

from django.db import migrations


def fix(apps, schema_editor):
    """Bare <br> crashes the Wagtail editor (Draftail wants <br/>)."""
    ContactPage = apps.get_model("content", "ContactPage")
    fields = ("intro", "thank_you_text", "address_block")
    # values()/update() avoid instantiating the model (historical form pages lack Wagtail's mixin attrs)
    for row in ContactPage.objects.values("pk", *fields):
        fixed = {n: row[n].replace("<br>", "<br/>") for n in fields if "<br>" in row[n]}
        if fixed:
            ContactPage.objects.filter(pk=row["pk"]).update(**fixed)
    # The editor opens the latest revision, not the table row, so repair those too.
    Revision = apps.get_model("wagtailcore", "Revision")
    for rev in Revision.objects.filter(content_type__model="contactpage"):
        text = json.dumps(rev.content)
        if "<br>" in text:
            rev.content = json.loads(text.replace("<br>", "<br/>"))
            rev.save(update_fields=["content"])


class Migration(migrations.Migration):
    dependencies = [
        ("content", "0002_announcementindexpage_display_end_and_more"),
        ("wagtailcore", "0098_apitoken"),
    ]
    operations = [migrations.RunPython(fix, migrations.RunPython.noop)]
