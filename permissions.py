from rest_framework import permissions


class ReviewPermission(permissions.BasePermission):
    """
    Разрешение для отзывов:
    - читать могут все;
    - создавать могут все (даже анонимы);
    - изменять и удалять — только авторизованные пользователи.
    """

    def has_permission(self, request, view):
        if request.method in permissions.SAFE_METHODS:
            return True
        if view.action == 'create':
            return True
        return request.user and request.user.is_authenticated
