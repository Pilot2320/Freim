"""Формы аутентификации, регистрации и редактирования профиля (ПР14)."""

from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm

User = get_user_model()


class LoginForm(AuthenticationForm):
    """Форма входа в систему, унаследованная от AuthenticationForm."""

    username = forms.CharField(
        label="Логин",
        widget=forms.TextInput(
            attrs={
                "class": "form-control",
                "placeholder": "Введите имя пользователя",
                "autofocus": True,
            }
        ),
    )
    password = forms.CharField(
        label="Пароль",
        strip=False,
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control",
                "placeholder": "Введите пароль",
                "autocomplete": "current-password",
            }
        ),
    )


class CustomUserCreationForm(UserCreationForm):
    """Форма регистрации нового пользователя на базе UserCreationForm."""

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "name", "email")
        labels = {
            "username": "Логин",
            "name": "Отображаемое имя",
            "email": "Электронная почта",
        }
        widgets = {
            "username": forms.TextInput(attrs={"class": "form-control"}),
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["password1"].widget.attrs.update({"class": "form-control"})
        self.fields["password2"].widget.attrs.update({"class": "form-control"})

    def clean_email(self):
        """Проверка уникальности адреса электронной почты."""
        email = self.cleaned_data.get("email", "").strip()
        if not email:
            raise forms.ValidationError("Укажите адрес электронной почты.")
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError(
                "Пользователь с таким email уже зарегистрирован."
            )
        return email

    def clean_name(self):
        """Проверка минимальной длины отображаемого имени."""
        name = self.cleaned_data.get("name", "").strip()
        if len(name) < 2:
            raise forms.ValidationError(
                "Имя должно содержать не менее 2 символов."
            )
        return name


class UserProfileForm(forms.ModelForm):
    """Форма редактирования профиля текущего пользователя (без логина)."""

    class Meta:
        model = User
        fields = ("name", "email")
        labels = {
            "name": "Отображаемое имя",
            "email": "Электронная почта",
        }
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
            "email": forms.EmailInput(attrs={"class": "form-control"}),
        }

    def clean_email(self):
        """Проверка уникальности email при редактировании профиля."""
        email = self.cleaned_data.get("email", "").strip()
        qs = User.objects.filter(email__iexact=email).exclude(
            pk=self.instance.pk
        )
        if qs.exists():
            raise forms.ValidationError(
                "Этот адрес электронной почты уже занят."
            )
        return email
