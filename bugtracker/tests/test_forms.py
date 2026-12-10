"""Тесты валидации и бизнес-правил форм ErrorForm и ErrorFilterForm (ПР15)."""

from bugtracker.forms import ErrorFilterForm, ErrorForm
from bugtracker.models import Priority, Severity


def test_error_form_rejects_short_fields_and_critical_low_priority(
    developer,
    status_new,
):
    """Проверяет отклонение коротких полей и конфликта CRITICAL + LOW."""
    short_form = ErrorForm(
        data={
            "title": "Абв",
            "description": "Коротко",
            "severity": Severity.MINOR,
            "priority": Priority.LOW,
            "status": status_new.id,
            "developer": developer.id,
        }
    )
    assert not short_form.is_valid()
    assert "title" in short_form.errors
    assert "description" in short_form.errors

    conflict_form = ErrorForm(
        data={
            "title": "Критичный сбой платёжного шлюза",
            "description": "Подробное описание критичной ошибки оплаты.",
            "severity": Severity.CRITICAL,
            "priority": Priority.LOW,
            "status": status_new.id,
            "developer": developer.id,
        }
    )
    assert not conflict_form.is_valid()
    assert conflict_form.non_field_errors()


def test_error_form_rejects_duplicate_active_title(
    error,
    developer,
    status_new,
):
    """Проверяет запрет дубликата активной ошибки без учёта регистра."""
    dup_form = ErrorForm(
        data={
            "title": error.title.upper(),
            "description": "Повторное описание уже активной ошибки.",
            "severity": Severity.MAJOR,
            "priority": Priority.MEDIUM,
            "status": status_new.id,
            "developer": developer.id,
        }
    )
    assert not dup_form.is_valid()
    assert "title" in dup_form.errors


def test_error_form_allows_closed_title_and_self_edit(
    error,
    closed_error,
    developer,
    status_new,
):
    """Проверяет повтор заголовка закрытой ошибки и редактирование себя."""
    reopen_form = ErrorForm(
        data={
            "title": closed_error.title,
            "description": "Повторное проявление ранее закрытой ошибки.",
            "severity": Severity.MINOR,
            "priority": Priority.MEDIUM,
            "status": status_new.id,
            "developer": developer.id,
        }
    )
    assert reopen_form.is_valid(), reopen_form.errors

    self_edit_form = ErrorForm(
        data={
            "title": error.title,
            "description": "Уточнённое описание без изменения заголовка.",
            "severity": error.severity,
            "priority": Priority.HIGH,
            "status": status_new.id,
            "developer": developer.id,
        },
        instance=error,
    )
    assert self_edit_form.is_valid(), self_edit_form.errors


def test_error_filter_form_valid_and_invalid(status_new):
    """Проверяет валидацию параметров фильтрации списка ошибок."""
    valid_filter = ErrorFilterForm(
        data={"status": str(status_new.id), "severity": Severity.CRITICAL}
    )
    assert valid_filter.is_valid()
    assert valid_filter.cleaned_data["status"] == status_new

    invalid_filter = ErrorFilterForm(data={"status": "invalid_pk"})
    assert not invalid_filter.is_valid()
    assert "status" in invalid_filter.errors
