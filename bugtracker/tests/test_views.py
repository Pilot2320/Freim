"""Тесты представлений, разграничения доступа и HTTP-методов (ПР15)."""

from io import BytesIO

from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from PIL import Image

from bugtracker.models import Error, Priority, Severity


def _build_test_image():
    buf = BytesIO()
    img = Image.new("RGB", (24, 24), color=(40, 120, 200))
    img.save(buf, format="PNG")
    buf.seek(0)
    return SimpleUploadedFile(
        "screen.png",
        buf.read(),
        content_type="image/png",
    )


def test_error_list_shows_only_current_user_errors(
    authenticated_client,
    user,
    developer,
    status_new,
    error,
    another_user_error,
):
    """Проверяет, что в списке выводятся только собственные ошибки автора."""
    second_own = Error.objects.create(
        title="Вторая собственная ошибка пользователя",
        description="Описание второй собственной ошибки для проверки списка.",
        severity=Severity.MINOR,
        priority=Priority.LOW,
        status=status_new,
        user=user,
        developer=developer,
    )
    response = authenticated_client.get(reverse("bugtracker:error_list"))
    assert response.status_code == 200
    items = list(response.context["errors"])
    assert len(items) == 2
    assert error in items
    assert second_own in items
    assert another_user_error not in items
    assert "<title>Список ошибок — Freim</title>" in (
        response.content.decode("utf-8")
    )


def test_second_user_list_with_shared_fixtures(
    client,
    another_user,
    another_user_error,
    error,
):
    """Проверяет список второго пользователя с общими фикстурами conftest."""
    client.force_login(another_user)
    response = client.get(reverse("bugtracker:error_list"))
    assert response.status_code == 200
    items = list(response.context["errors"])
    assert items == [another_user_error]
    assert error not in items


def test_error_detail_own_and_missing(authenticated_client, error):
    """Проверяет просмотр собственной карточки и 404 для несуществующей."""
    ok_url = reverse("bugtracker:error_detail", kwargs={"error_id": error.id})
    ok_resp = authenticated_client.get(ok_url)
    assert ok_resp.status_code == 200
    assert ok_resp.context["error"] == error
    html = ok_resp.content.decode("utf-8")
    assert error.developer.name in html

    missing_url = reverse("bugtracker:error_detail", kwargs={"error_id": 9999})
    assert authenticated_client.get(missing_url).status_code == 404


def test_anonymous_redirected_from_protected_views(client, error):
    """Проверяет редирект анонимного клиента на страницу входа."""
    protected_urls = [
        reverse("bugtracker:error_list"),
        reverse("bugtracker:error_create"),
        reverse("bugtracker:error_detail", kwargs={"error_id": error.id}),
        reverse("bugtracker:error_edit", kwargs={"error_id": error.id}),
    ]
    login_path = reverse("users:login")
    for url in protected_urls:
        resp = client.get(url)
        assert resp.status_code == 302
        assert login_path in resp.url


def test_foreign_error_view_edit_and_close_forbidden(
    authenticated_client,
    another_user_error,
):
    """Проверяет запрет просмотра, изменения и закрытия чужой ошибки (404)."""
    detail_url = reverse(
        "bugtracker:error_detail",
        kwargs={"error_id": another_user_error.id},
    )
    edit_url = reverse(
        "bugtracker:error_edit",
        kwargs={"error_id": another_user_error.id},
    )
    close_url = reverse(
        "bugtracker:error_close",
        kwargs={"error_id": another_user_error.id},
    )

    assert authenticated_client.get(detail_url).status_code == 404
    assert authenticated_client.get(edit_url).status_code == 404
    edit_post = authenticated_client.post(
        edit_url,
        data={
            "title": "Попытка взлома заголовка",
            "description": "Попытка изменить чужую запись.",
            "severity": Severity.MINOR,
            "priority": Priority.LOW,
            "status": another_user_error.status_id,
            "developer": another_user_error.developer_id,
        },
    )
    assert edit_post.status_code == 404
    assert authenticated_client.post(close_url).status_code == 404

    another_user_error.refresh_from_db()
    assert another_user_error.title == "Чужая ошибка второго пользователя"
    assert another_user_error.status.name == "Новая"


def test_create_and_edit_preserve_owner_and_integrity(
    authenticated_client,
    user,
    developer,
    status_new,
    tmp_path,
    settings,
):
    """Проверяет назначение автора при создании и целостность при правке."""
    settings.MEDIA_ROOT = tmp_path
    create_resp = authenticated_client.post(
        reverse("bugtracker:error_create"),
        data={
            "title": "Новая ошибка загрузки файла",
            "description": "Подробное описание ошибки со скриншотом.",
            "severity": Severity.MAJOR,
            "priority": Priority.MEDIUM,
            "status": status_new.id,
            "developer": developer.id,
            "screenshot": _build_test_image(),
        },
    )
    assert create_resp.status_code == 302
    created = Error.objects.get(title="Новая ошибка загрузки файла")
    assert created.user == user
    assert bool(created.screenshot)

    count_before = Error.objects.count()
    edit_url = reverse(
        "bugtracker:error_edit",
        kwargs={"error_id": created.id},
    )
    edit_resp = authenticated_client.post(
        edit_url,
        data={
            "title": "Обновлённая ошибка загрузки файла",
            "description": "Изменённое описание с повышением приоритета.",
            "severity": Severity.CRITICAL,
            "priority": Priority.HIGH,
            "status": status_new.id,
            "developer": developer.id,
        },
    )
    assert edit_resp.status_code == 302
    assert Error.objects.count() == count_before
    created.refresh_from_db()
    assert created.title == "Обновлённая ошибка загрузки файла"
    assert created.priority == Priority.HIGH
    assert created.user == user


def test_close_http_methods_and_repeated_close(
    authenticated_client,
    error,
    closed_error,
    fixed_error,
):
    """Проверяет HTTP-методы закрытия и отклонение повторного закрытия."""
    close_url = reverse(
        "bugtracker:error_close",
        kwargs={"error_id": error.id},
    )

    # GET запрещён декоратором @require_POST (405) и не меняет статус
    get_resp = authenticated_client.get(close_url)
    assert get_resp.status_code == 405
    error.refresh_from_db()
    assert error.status.name == "Новая"

    # POST закрывает активную ошибку
    post_resp = authenticated_client.post(close_url)
    assert post_resp.status_code == 302
    error.refresh_from_db()
    assert error.status.name == "Закрыта"

    # Повторное закрытие закрытой или исправленной записи -> 404 без изменений
    closed_url = reverse(
        "bugtracker:error_close",
        kwargs={"error_id": closed_error.id},
    )
    fixed_url = reverse(
        "bugtracker:error_close",
        kwargs={"error_id": fixed_error.id},
    )
    assert authenticated_client.post(closed_url).status_code == 404
    assert authenticated_client.post(fixed_url).status_code == 404
    fixed_error.refresh_from_db()
    assert fixed_error.status.name == "Исправлена"


def test_search_view_filters_results(client, error, closed_error):
    """Проверяет публичную страницу поиска ошибок по тексту и серьёзности."""
    url = reverse("bugtracker:search")
    resp = client.get(url, {"severity": Severity.CRITICAL})
    assert resp.status_code == 200
    html = resp.content.decode("utf-8")
    assert error.title in html
    assert closed_error.title not in html
