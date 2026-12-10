"""Тесты пользовательской модели User, хеширования пароля и прав (ПР15)."""

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group, Permission

User = get_user_model()


def test_user_creation_and_password_hashing(db):
    """Проверяет создание пользователя и хранение пароля в виде хеша."""
    raw_pass = "MySecretPass2026!"
    created = User.objects.create_user(
        username="ivan_tester",
        email="ivan_tester@example.com",
        name="Иван Тестировщик",
        password=raw_pass,
    )

    assert created.pk is not None
    assert created.password != raw_pass
    assert created.check_password(raw_pass)
    assert not created.check_password("wrong_password")
    assert str(created) == "Иван Тестировщик"


def test_user_str_fallback_to_username(db):
    """Проверяет возврат логина в __str__(), если поле name пустое."""
    no_name_user = User.objects.create_user(
        username="login_only",
        email="login_only@example.com",
        password="MySecretPass2026!",
    )
    assert str(no_name_user) == "login_only"


def test_custom_permission_and_group_assignment(user):
    """Проверяет назначение группы и кастомного разрешения модели Error."""
    perm = Permission.objects.get(
        content_type__app_label="bugtracker",
        codename="can_close_any_error",
    )
    group = Group.objects.create(name="Тестовые менеджеры")
    group.permissions.add(perm)
    user.groups.add(group)

    fresh_user = User.objects.get(pk=user.pk)
    assert fresh_user.has_perm("bugtracker.can_close_any_error")
