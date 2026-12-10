"""Представления регистрации и редактирования профиля пользователей (ПР14)."""

from django.contrib.auth import get_user_model
from django.contrib.auth.mixins import LoginRequiredMixin
from django.urls import reverse_lazy
from django.views.generic import CreateView, TemplateView, UpdateView

from freim_project.utils import DataMixin

from .forms import CustomUserCreationForm, UserProfileForm

User = get_user_model()


class RegisterView(DataMixin, CreateView):
    """Регистрация нового пользователя через CreateView."""

    form_class = CustomUserCreationForm
    template_name = "users/register.html"
    title_page = "Регистрация"
    success_url = reverse_lazy("users:register_done")


class RegisterDoneView(DataMixin, TemplateView):
    """Страница успешного завершения регистрации."""

    template_name = "users/register_done.html"
    title_page = "Регистрация завершена"


class ProfileUpdateView(LoginRequiredMixin, DataMixin, UpdateView):
    """Просмотр и редактирование собственного профиля пользователя."""

    model = User
    form_class = UserProfileForm
    template_name = "users/profile.html"
    title_page = "Профиль пользователя"
    success_url = reverse_lazy("users:profile")

    def get_object(self, queryset=None):
        """Возвращает только текущего авторизованного пользователя."""
        return self.request.user
