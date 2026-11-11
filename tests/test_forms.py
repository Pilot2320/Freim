"""Тесты веб-форм Django, валидации, CRUD и загрузки изображений (ПР11)."""

from io import BytesIO
import os

import django
from PIL import Image
import pytest

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "freim_project.settings")
django.setup()

from django.core.files.uploadedfile import SimpleUploadedFile  # noqa: E402
from django.test import Client  # noqa: E402
from django.urls import reverse  # noqa: E402

from bugtracker.forms import ErrorFilterForm, ErrorForm  # noqa: E402
from bugtracker.models import (  # noqa: E402
    Developer,
    Error,
    Priority,
    Severity,
    Status,
    User,
)


@pytest.fixture
def client():
    return Client()


def _create_test_png():
    buf = BytesIO()
    img = Image.new("RGB", (32, 32), color=(220, 50, 50))
    img.save(buf, format="PNG")
    buf.seek(0)
    return SimpleUploadedFile(
        "test_bug.png", buf.read(), content_type="image/png"
    )


def test_error_filter_form_valid_and_invalid(client):
    st = Status.objects.first()
    form_ok = ErrorFilterForm(
        data={"status": str(st.id), "severity": Severity.CRITICAL}
    )
    assert form_ok.is_valid()
    assert form_ok.cleaned_data["status"] == st

    form_bad = ErrorFilterForm(data={"status": "not_an_id"})
    assert not form_bad.is_valid()
    assert "status" in form_bad.errors

    # View handles invalid GET param cleanly without 500 error
    resp = client.get(reverse("bugtracker:error_list"), {"status": "abc"})
    assert resp.status_code == 200


def test_error_form_validation_rules():
    st = Status.objects.filter(name="Новая").first() or Status.objects.first()
    dev = Developer.objects.first()
    usr = User.objects.first()

    # Short title & short description
    bad_form = ErrorForm(
        data={
            "title": "Абв",
            "description": "Мало",
            "severity": Severity.MINOR,
            "priority": Priority.LOW,
            "status": st.id,
            "developer": dev.id,
            "user": usr.id,
        }
    )
    assert not bad_form.is_valid()
    assert "title" in bad_form.errors
    assert "description" in bad_form.errors

    # Cross-field non_field_errors: CRITICAL + LOW
    conflict_form = ErrorForm(
        data={
            "title": "Критичный баг без приоритета",
            "description": "Подробное описание критичной ошибки системы.",
            "severity": Severity.CRITICAL,
            "priority": Priority.LOW,
            "status": st.id,
            "developer": dev.id,
            "user": usr.id,
        }
    )
    assert not conflict_form.is_valid()
    assert conflict_form.non_field_errors()


def test_error_create_update_close_and_upload(client):
    st_new = Status.objects.filter(name="Новая").first()
    dev = Developer.objects.first()
    usr = User.objects.first()

    # GET create form
    create_url = reverse("bugtracker:error_create")
    get_resp = client.get(create_url)
    assert get_resp.status_code == 200
    assert 'enctype="multipart/form-data"' in get_resp.content.decode("utf-8")

    # POST create with image upload
    uploaded = _create_test_png()
    post_resp = client.post(
        create_url,
        data={
            "title": "Тестовая форма ошибки ПР11",
            "description": "Подробное описание для проверки создания.",
            "severity": Severity.MAJOR,
            "priority": Priority.MEDIUM,
            "status": st_new.id,
            "developer": dev.id,
            "user": usr.id,
            "screenshot": uploaded,
        },
    )
    assert post_resp.status_code == 302
    created = Error.objects.get(title="Тестовая форма ошибки ПР11")
    assert bool(created.screenshot)

    try:
        # Duplicate active title rejected on create
        dup_resp = client.post(
            create_url,
            data={
                "title": "Тестовая форма ошибки ПР11",
                "description": "Еще одно подробное описание дубликата.",
                "severity": Severity.MINOR,
                "priority": Priority.LOW,
                "status": st_new.id,
                "developer": dev.id,
                "user": usr.id,
            },
        )
        assert dup_resp.status_code == 200
        assert "уже зарегистрирована" in dup_resp.content.decode("utf-8")

        # Edit existing record keeping the same title (exclude(pk=pk))
        edit_url = reverse(
            "bugtracker:error_edit", kwargs={"error_id": created.id}
        )
        edit_resp = client.post(
            edit_url,
            data={
                "title": "Тестовая форма ошибки ПР11",
                "description": "Обновленное описание ошибки в форме.",
                "severity": Severity.MAJOR,
                "priority": Priority.HIGH,
                "status": st_new.id,
                "developer": dev.id,
                "user": usr.id,
            },
        )
        assert edit_resp.status_code == 302
        created.refresh_from_db()
        assert created.priority == Priority.HIGH

        # Edit missing ID -> 404
        missing_edit = reverse(
            "bugtracker:error_edit", kwargs={"error_id": 99999}
        )
        assert client.get(missing_edit).status_code == 404

        # Close error: GET -> 405, POST -> 302 and status becomes Закрыта
        close_url = reverse(
            "bugtracker:error_close", kwargs={"error_id": created.id}
        )
        assert client.get(close_url).status_code == 405
        close_resp = client.post(close_url)
        assert close_resp.status_code == 302
        created.refresh_from_db()
        assert created.status.name == "Закрыта"

        # Closing already closed error -> 404 (not in active())
        assert client.post(close_url).status_code == 404
    finally:
        if created.screenshot:
            created.screenshot.delete(save=False)
        created.delete()
