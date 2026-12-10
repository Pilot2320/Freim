"""Контекстный процессор прав и навигации пользователей (ПР14)."""


def navigation_context(request):
    """Передаёт в шаблоны признак прав менеджера ошибок."""
    is_manager = (
        request.user.is_authenticated
        and request.user.has_perm("bugtracker.change_error")
    )
    return {"is_manager": is_manager}
