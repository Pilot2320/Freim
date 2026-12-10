"""Тесты форм регистрации CustomUserCreationForm и профиля (ПР15)."""

from users.forms import CustomUserCreationForm, UserProfileForm


def test_registration_form_valid_and_duplicate_username(db, user):
    """Проверяет валидные данные регистрации и отклонение занятого логина."""
    valid_form = CustomUserCreationForm(
        data={
            "username": "brand_new_user",
            "name": "Новый Автор",
            "email": "brand_new@example.com",
            "password1": "ValidStrongPass99!",
            "password2": "ValidStrongPass99!",
        }
    )
    assert valid_form.is_valid(), valid_form.errors

    dup_username_form = CustomUserCreationForm(
        data={
            "username": user.username,
            "name": "Дубликат Логина",
            "email": "unique_mail@example.com",
            "password1": "ValidStrongPass99!",
            "password2": "ValidStrongPass99!",
        }
    )
    assert not dup_username_form.is_valid()
    assert "username" in dup_username_form.errors


def test_registration_form_rejects_duplicate_email_and_mismatched_passwords(
    user,
):
    """Проверяет отклонение дубликата email и несовпадающих паролей."""
    dup_email_form = CustomUserCreationForm(
        data={
            "username": "unique_login_2",
            "name": "Дубликат Почты",
            "email": user.email.upper(),
            "password1": "ValidStrongPass99!",
            "password2": "ValidStrongPass99!",
        }
    )
    assert not dup_email_form.is_valid()
    assert "email" in dup_email_form.errors

    mismatch_form = CustomUserCreationForm(
        data={
            "username": "unique_login_3",
            "name": "Разные Пароли",
            "email": "diff_pass@example.com",
            "password1": "ValidStrongPass99!",
            "password2": "AnotherStrongPass11!",
        }
    )
    assert not mismatch_form.is_valid()
    assert "password2" in mismatch_form.errors


def test_user_profile_form_excludes_username_and_checks_email(
    user,
    another_user,
):
    """Проверяет редактируемые поля профиля и защиту от чужого email."""
    assert "username" not in UserProfileForm.Meta.fields

    ok_form = UserProfileForm(
        data={"name": "Обновлённое Имя", "email": user.email},
        instance=user,
    )
    assert ok_form.is_valid(), ok_form.errors

    conflict_form = UserProfileForm(
        data={"name": "Обновлённое Имя", "email": another_user.email},
        instance=user,
    )
    assert not conflict_form.is_valid()
    assert "email" in conflict_form.errors
