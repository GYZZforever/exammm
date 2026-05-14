"""Роли приложения: через группы Django и флаг суперпользователя."""

GROUP_ADMIN = 'admin'
GROUP_MANAGER = 'manager'
GROUP_CLIENT = 'client'

def get_user_role(user):
    if not user.is_authenticated:
        return 'guest'
    if user.is_superuser or user.groups.filter(name=GROUP_ADMIN).exists():
        return 'admin'
    if user.groups.filter(name=GROUP_MANAGER).exists():
        return 'manager'
    if user.groups.filter(name=GROUP_CLIENT).exists():
        return 'client'
    return 'guest'
