"""Тесты конфигурации Django Admin и контекстного процессора (ПР10–ПР15)."""

from django.contrib import admin
from django.contrib.admin.sites import AdminSite
from django.contrib.messages.storage.fallback import FallbackStorage
from django.contrib.sessions.backends.db import SessionStore
from django.test import RequestFactory
from django.urls import reverse

from bugtracker.admin import (
    DeveloperAdmin,
    ErrorAdmin,
    ErrorInline,
    UserAdmin,
)
from bugtracker.context_processors import bugtracker_context
from bugtracker.models import Developer, Error, Priority, Status, User


def test_admin_models_and_inlines_configured():
    """Проверяет регистрацию моделей и наличие ErrorInline."""
    assert Error in admin.site._registry
    assert Developer in admin.site._registry
    assert User in admin.site._registry
    assert Status in admin.site._registry

    site = AdminSite()
    dev_admin = DeveloperAdmin(Developer, site)
    user_admin = UserAdmin(User, site)
    assert ErrorInline in dev_admin.inlines
    assert ErrorInline in user_admin.inlines


def test_admin_actions_and_views(client, admin_user_fixture, error):
    """Проверяет доступность админ-панели и групповые действия ErrorAdmin."""
    client.force_login(admin_user_fixture)
    resp = client.get(reverse("admin:bugtracker_error_changelist"))
    assert resp.status_code == 200

    site = AdminSite()
    error_admin = ErrorAdmin(Error, site)
    rf = RequestFactory()
    request = rf.post("/")
    request.user = admin_user_fixture
    request.session = SessionStore()
    request._messages = FallbackStorage(request)

    qs = Error.objects.filter(pk=error.id)
    error_admin.make_high_priority(request, qs)
    error_admin.mark_closed(request, qs)
    error.refresh_from_db()
    assert error.priority == Priority.HIGH
    assert error.status.name == "Закрыта"


def test_bugtracker_context_processor(error, closed_error):
    """Проверяет счётчики глобального контекстного процессора."""
    request = RequestFactory().get("/")
    ctx = bugtracker_context(request)
    assert ctx["site_name"] == "Freim"
    assert ctx["total_errors_count"] == 2
    assert ctx["active_errors_count"] == 1
    assert ctx["critical_errors_count"] == 1
