"""Общие фикстуры pytest и pytest-django для проекта Freim (ПР15)."""

from django.contrib.auth import get_user_model
import pytest

from bugtracker.models import Developer, Error, Priority, Severity, Status

User = get_user_model()


@pytest.fixture
def user(db):
    """Создаёт основного тестового пользователя."""
    return User.objects.create_user(
        username="test_user",
        email="test_user@example.com",
        name="Тестовый Пользователь",
        password="StrongPassword123!",
    )


@pytest.fixture
def another_user(db):
    """Создаёт второго тестового пользователя для проверки доступа."""
    return User.objects.create_user(
        username="another_user",
        email="another_user@example.com",
        name="Другой Пользователь",
        password="StrongPassword123!",
    )


@pytest.fixture
def admin_user_fixture(db):
    """Создаёт суперпользователя для тестирования админ-панели."""
    return User.objects.create_superuser(
        username="admin_fixture",
        email="admin_fixture@example.com",
        name="Администратор Тестов",
        password="AdminPassword123!",
    )


@pytest.fixture
def authenticated_client(client, user):
    """Возвращает клиент с авторизованным основным пользователем."""
    client.force_login(user)
    return client


@pytest.fixture
def developer(db):
    """Создаёт тестового разработчика."""
    return Developer.objects.create(
        name="Алексей Смирнов",
        specialization="Backend / Django",
    )


@pytest.fixture
def status_new(db):
    """Статус 'Новая'."""
    status, _ = Status.objects.get_or_create(name="Новая")
    return status


@pytest.fixture
def status_in_progress(db):
    """Статус 'В работе'."""
    status, _ = Status.objects.get_or_create(name="В работе")
    return status


@pytest.fixture
def status_fixed(db):
    """Статус 'Исправлена'."""
    status, _ = Status.objects.get_or_create(name="Исправлена")
    return status


@pytest.fixture
def status_closed(db):
    """Статус 'Закрыта'."""
    status, _ = Status.objects.get_or_create(name="Закрыта")
    return status


@pytest.fixture
def error(db, user, developer, status_new):
    """Создаёт активную ошибку основного тестового пользователя."""
    return Error.objects.create(
        title="Ошибка авторизации по токену",
        description="При отправке корректного токена возвращается код 500.",
        severity=Severity.CRITICAL,
        priority=Priority.HIGH,
        status=status_new,
        user=user,
        developer=developer,
    )


@pytest.fixture
def closed_error(db, user, developer, status_closed):
    """Создаёт закрытую ошибку основного пользователя."""
    return Error.objects.create(
        title="Закрытая ошибка верстки шапки",
        description="В мобильной версии съезжал логотип в навигации.",
        severity=Severity.MINOR,
        priority=Priority.LOW,
        status=status_closed,
        user=user,
        developer=developer,
    )


@pytest.fixture
def fixed_error(db, user, developer, status_fixed):
    """Создаёт исправленную ошибку основного пользователя."""
    return Error.objects.create(
        title="Исправленная ошибка экспорта отчёта",
        description="Некорректная кодировка UTF-8 при выгрузке отчёта.",
        severity=Severity.MAJOR,
        priority=Priority.MEDIUM,
        status=status_fixed,
        user=user,
        developer=developer,
    )


@pytest.fixture
def another_user_error(db, another_user, developer, status_new):
    """Создаёт активную ошибку второго пользователя."""
    return Error.objects.create(
        title="Чужая ошибка второго пользователя",
        description="Подробное описание ошибки, принадлежащей другому автору.",
        severity=Severity.MAJOR,
        priority=Priority.MEDIUM,
        status=status_new,
        user=another_user,
        developer=developer,
    )
