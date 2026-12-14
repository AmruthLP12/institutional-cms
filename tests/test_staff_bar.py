import pytest
from django.contrib.auth.models import User

from apps.news.models import NewsIndexPage


@pytest.fixture
def news_index(home_page):
    idx = NewsIndexPage(title="News", slug="news")
    home_page.add_child(instance=idx)
    idx.save_revision().publish()
    return idx


@pytest.mark.django_db
class TestStaffBar:
    def test_anonymous_sees_no_bar(self, client, news_index):
        assert b"Staff tools" not in client.get(news_index.url).content

    def test_visitor_without_admin_access_sees_no_bar(self, client, news_index):
        User.objects.create_user("visitor", password="pw")
        client.login(username="visitor", password="pw")
        assert b"Staff tools" not in client.get(news_index.url).content

    def test_superuser_gets_edit_and_add_links(self, client, admin_user, news_index):
        client.force_login(admin_user)
        html = client.get(news_index.url).content.decode()
        assert "Staff tools" in html
        assert f"/admin/pages/{news_index.pk}/edit/" in html
        assert f"/admin/pages/add/news/newspage/{news_index.pk}/" in html

    def test_editor_gets_edit_link(self, client, editor_user, news_index):
        from django.core.management import call_command

        call_command("setup_groups")
        client.force_login(editor_user)
        html = client.get(news_index.url).content.decode()
        assert "Staff tools" in html
        assert f"/admin/pages/{news_index.pk}/edit/" in html
