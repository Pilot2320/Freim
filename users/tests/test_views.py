"""Тесты представлений регистрации, входа, выхода, профиля и пароля (ПР15)."""

from django.contrib.auth import get_user_model
from django.urls import reverse

User = get_user_model()


def test_register_view_creates_user_and_redirects(client, db):
    """Проверяет регистрацию нового пользователя через RegisterView."""
    response = client.post(
        reverse("users:register"),
        data={
            "username": "registered_via_view",
            "name": "Екатерина Новикова",
            "email": "ekaterina@example.com",
            "password1": "SafeRegisterPass42!",
            "password2": "SafeRegisterPass42!",
        },
    )
    assert response.status_code == 302
    assert response.url == reverse("users:register_done")

    created = User.objects.get(username="registered_via_view")
    assert created.name == "Екатерина Новикова"
    assert created.check_password("SafeRegisterPass42!")


def test_login_and_logout_flow(client, user):
    """Проверяет вход с верным/неверным паролем и выход через POST."""
    bad_login = client.post(
        reverse("users:login"),
        data={"username": user.username, "password": "WrongPassword!"},
    )
    assert bad_login.status_code == 200
    assert "_auth_user_id" not in client.session

    ok_login = client.post(
        reverse("users:login"),
        data={"username": user.username, "password": "StrongPassword123!"},
    )
    assert ok_login.status_code == 302
    assert ok_login.url == reverse("homepage:index")
    assert client.session.get("_auth_user_id") == str(user.pk)

    logout_resp = client.post(reverse("users:logout"))
    assert logout_resp.status_code == 302
    assert "_auth_user_id" not in client.session


def test_profile_update_saves_changes_and_keeps_username(
    authenticated_client,
    user,
):
    """Проверяет обновление профиля и неизменность username."""
    original_username = user.username
    response = authenticated_client.post(
        reverse("users:profile"),
        data={
            "username": "hacked_username",
            "name": "Новое Отображаемое Имя",
            "email": "updated_mail@example.com",
        },
    )
    assert response.status_code == 302
    assert response.url == reverse("users:profile")

    user.refresh_from_db()
    assert user.name == "Новое Отображаемое Имя"
    assert user.email == "updated_mail@example.com"
    assert user.username == original_username


def test_anonymous_cannot_open_profile(client):
    """Проверяет перенаправление анонимного посетителя со страницы профиля."""
    resp = client.get(reverse("users:profile"))
    assert resp.status_code == 302
    assert reverse("users:login") in resp.url


def test_password_reset_writes_email_file(client, user, tmp_path, settings):
    """Проверяет генерацию письма восстановления пароля в файловый бэкенд."""
    settings.EMAIL_BACKEND = "django.core.mail.backends.filebased.EmailBackend"
    settings.EMAIL_FILE_PATH = tmp_path

    resp = client.post(
        reverse("users:password_reset"),
        data={"email": user.email},
    )
    assert resp.status_code == 302
    assert resp.url == reverse("users:password_reset_done")
    files = list(tmp_path.iterdir())
    assert len(files) == 1
    assert "/users/reset/" in files[0].read_text(encoding="utf-8")
