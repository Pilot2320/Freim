"""Тесты моделей, связей и бизнес-методов приложения bugtracker (ПР15)."""

from django.urls import reverse

from bugtracker.models import Developer, Error, Priority, Severity, Status


def test_developer_status_and_error_creation_and_relations(db, user):
    """Проверяет создание объектов, их поля, связи и __str__()."""
    dev = Developer.objects.create(
        name="Мария Волкова",
        specialization="Frontend",
    )
    st = Status.objects.create(name="Новая")
    err = Error.objects.create(
        title="Не работает кнопка отправки формы",
        description="При клике на кнопку Submit форма не отправляется.",
        severity=Severity.MAJOR,
        priority=Priority.HIGH,
        status=st,
        user=user,
        developer=dev,
    )

    assert dev.pk is not None
    assert st.pk is not None
    assert err.pk is not None
    assert err.developer == dev
    assert err.status == st
    assert err.user == user
    assert err in dev.errors.all()
    assert err in st.errors.all()
    assert err in user.errors.all()

    assert str(dev) == "Мария Волкова (Frontend)"
    assert str(st) == "Новая"
    assert str(err) == f"#{err.id} Не работает кнопка отправки формы"
    assert err.get_absolute_url() == reverse(
        "bugtracker:error_detail",
        kwargs={"error_id": err.id},
    )


def test_error_close_method_sets_closed_status(db, user, developer):
    """Проверяет перевод ошибки в статус 'Закрыта' методом close()."""
    st_new = Status.objects.create(name="Новая")
    err = Error.objects.create(
        title="Ошибка таймаута соединения",
        description="Соединение обрывается через 3 секунды ожидания.",
        severity=Severity.MINOR,
        priority=Priority.LOW,
        status=st_new,
        user=user,
        developer=developer,
    )

    err.close()
    err.refresh_from_db()
    assert err.status.name == "Закрыта"
