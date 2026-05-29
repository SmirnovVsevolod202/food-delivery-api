from rest_framework import viewsets, status
from rest_framework.response import Response
from rest_framework_extensions.cache.decorators import cache_response

from .models import Category, Restaurant, MenuItem, Order, OrderItem, Review
from .serializers import (
    CategorySerializer, RestaurantSerializer, MenuItemSerializer,
    OrderSerializer, OrderItemSerializer, ReviewSerializer,
)
from .permissions import ReviewPermission


# ─────────────────────────── CATEGORIES ────────────────────────────────────

class CategoryViewSet(viewsets.ModelViewSet):
    """
    Категории блюд (пицца, суши, бургеры …).

    GET  /api/v1/categories/          — список всех категорий (фильтр: ?name=)
    GET  /api/v1/categories/{id}/     — одна категория
    POST /api/v1/categories/          — создать одну или несколько (массив JSON)
    PATCH /api/v1/categories/{id}/    — частичное обновление
    PATCH /api/v1/categories/         — массовое обновление (массив с id)
    DELETE /api/v1/categories/{id}/   — удалить одну
    DELETE /api/v1/categories/?ids=1,2 — удалить несколько
    """

    serializer_class = CategorySerializer
    queryset = Category.objects.all()

    def get_queryset(self):
        qs = super().get_queryset()
        name = self.request.query_params.get('name')
        if name:
            qs = qs.filter(name__icontains=name)
        return qs

    @cache_response(60 * 15)
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        many = isinstance(request.data, list)
        serializer = self.get_serializer(data=request.data, many=many)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def partial_update(self, request, *args, **kwargs):
        many = isinstance(request.data, list)
        if many:
            instances = [Category.objects.get(pk=item['id']) for item in request.data]
            serializer = self.get_serializer(instances, data=request.data, partial=True, many=True)
        else:
            instance = self.get_object()
            serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        ids = request.query_params.get('ids')
        if ids:
            ids_list = [int(pk) for pk in ids.split(',')]
            Category.objects.filter(pk__in=ids_list).delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        return super().destroy(request, *args, **kwargs)


# ─────────────────────────── RESTAURANTS ───────────────────────────────────

class RestaurantViewSet(viewsets.ModelViewSet):
    """
    Рестораны, подключённые к сервису доставки.

    GET  /api/v1/restaurants/              — список (фильтр: ?name=, ?is_open=true)
    GET  /api/v1/restaurants/{id}/         — один ресторан
    POST /api/v1/restaurants/              — создать один или несколько
    PATCH /api/v1/restaurants/{id}/        — частичное обновление
    PATCH /api/v1/restaurants/             — массовое обновление
    DELETE /api/v1/restaurants/{id}/       — удалить один
    DELETE /api/v1/restaurants/?ids=1,2    — удалить несколько
    """

    serializer_class = RestaurantSerializer
    queryset = Restaurant.objects.all()

    def get_queryset(self):
        qs = super().get_queryset()
        name = self.request.query_params.get('name')
        is_open = self.request.query_params.get('is_open')
        if name:
            qs = qs.filter(name__icontains=name)
        if is_open is not None:
            qs = qs.filter(is_open=(is_open.lower() == 'true'))
        return qs

    @cache_response(60 * 15)
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        many = isinstance(request.data, list)
        serializer = self.get_serializer(data=request.data, many=many)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def partial_update(self, request, *args, **kwargs):
        many = isinstance(request.data, list)
        if many:
            instances = [Restaurant.objects.get(pk=item['id']) for item in request.data]
            serializer = self.get_serializer(instances, data=request.data, partial=True, many=True)
        else:
            instance = self.get_object()
            serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        ids = request.query_params.get('ids')
        if ids:
            ids_list = [int(pk) for pk in ids.split(',')]
            Restaurant.objects.filter(pk__in=ids_list).delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        return super().destroy(request, *args, **kwargs)


# ─────────────────────────── MENU ITEMS ────────────────────────────────────

class MenuItemViewSet(viewsets.ModelViewSet):
    """
    Позиции меню (блюда).

    GET  /api/v1/menu-items/                 — список (фильтр: ?restaurant_id=, ?category_id=, ?name=, ?is_available=true)
    GET  /api/v1/menu-items/{id}/            — одно блюдо
    POST /api/v1/menu-items/                 — создать одно или несколько
    PATCH /api/v1/menu-items/{id}/           — частичное обновление
    PATCH /api/v1/menu-items/               — массовое обновление
    DELETE /api/v1/menu-items/{id}/          — удалить одно
    DELETE /api/v1/menu-items/?ids=1,2       — удалить несколько
    """

    serializer_class = MenuItemSerializer
    queryset = MenuItem.objects.select_related('restaurant', 'category').all()

    def get_queryset(self):
        qs = super().get_queryset()
        restaurant_id = self.request.query_params.get('restaurant_id')
        category_id = self.request.query_params.get('category_id')
        name = self.request.query_params.get('name')
        is_available = self.request.query_params.get('is_available')
        if restaurant_id:
            qs = qs.filter(restaurant_id=restaurant_id)
        if category_id:
            qs = qs.filter(category_id=category_id)
        if name:
            qs = qs.filter(name__icontains=name)
        if is_available is not None:
            qs = qs.filter(is_available=(is_available.lower() == 'true'))
        return qs

    @cache_response(60 * 15)
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    def create(self, request, *args, **kwargs):
        many = isinstance(request.data, list)
        serializer = self.get_serializer(data=request.data, many=many)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def partial_update(self, request, *args, **kwargs):
        many = isinstance(request.data, list)
        if many:
            instances = [MenuItem.objects.get(pk=item['id']) for item in request.data]
            serializer = self.get_serializer(instances, data=request.data, partial=True, many=True)
        else:
            instance = self.get_object()
            serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        ids = request.query_params.get('ids')
        if ids:
            ids_list = [int(pk) for pk in ids.split(',')]
            MenuItem.objects.filter(pk__in=ids_list).delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        return super().destroy(request, *args, **kwargs)


# ─────────────────────────── ORDERS ────────────────────────────────────────

class OrderViewSet(viewsets.ModelViewSet):
    """
    Заказы.

    GET  /api/v1/orders/             — список (фильтр: ?status=, ?restaurant_id=)
    GET  /api/v1/orders/{id}/        — один заказ со всеми позициями
    POST /api/v1/orders/             — создать один или несколько заказов
    PATCH /api/v1/orders/{id}/       — обновить статус или адрес доставки
    PATCH /api/v1/orders/           — массовое обновление
    DELETE /api/v1/orders/{id}/      — удалить заказ
    DELETE /api/v1/orders/?ids=1,2   — удалить несколько
    """

    serializer_class = OrderSerializer
    queryset = Order.objects.select_related('customer', 'restaurant').prefetch_related('items').all()

    def get_queryset(self):
        qs = super().get_queryset()
        order_status = self.request.query_params.get('status')
        restaurant_id = self.request.query_params.get('restaurant_id')
        if order_status:
            qs = qs.filter(status=order_status)
        if restaurant_id:
            qs = qs.filter(restaurant_id=restaurant_id)
        return qs

    @cache_response(60 * 5)
    def retrieve(self, request, *args, **kwargs):
        return super().retrieve(request, *args, **kwargs)

    def perform_create(self, serializer):
        user = self.request.user if self.request.user.is_authenticated else None
        serializer.save(customer=user)

    def create(self, request, *args, **kwargs):
        many = isinstance(request.data, list)
        serializer = self.get_serializer(data=request.data, many=many)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def partial_update(self, request, *args, **kwargs):
        many = isinstance(request.data, list)
        if many:
            instances = [Order.objects.get(pk=item['id']) for item in request.data]
            serializer = self.get_serializer(instances, data=request.data, partial=True, many=True)
        else:
            instance = self.get_object()
            serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        ids = request.query_params.get('ids')
        if ids:
            ids_list = [int(pk) for pk in ids.split(',')]
            Order.objects.filter(pk__in=ids_list).delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        return super().destroy(request, *args, **kwargs)


# ─────────────────────────── REVIEWS ───────────────────────────────────────

class ReviewViewSet(viewsets.ModelViewSet):
    """
    Отзывы на рестораны.

    GET  /api/v1/reviews/              — список (фильтр: ?restaurant_id=, ?rating=)
    GET  /api/v1/reviews/{id}/         — один отзыв
    POST /api/v1/reviews/              — оставить отзыв (доступно анонимам)
    PATCH /api/v1/reviews/{id}/        — обновить отзыв (только авторизованным)
    DELETE /api/v1/reviews/{id}/       — удалить (только авторизованным)
    DELETE /api/v1/reviews/?ids=1,2    — удалить несколько
    """

    serializer_class = ReviewSerializer
    queryset = Review.objects.select_related('restaurant', 'author').all()
    permission_classes = [ReviewPermission]

    def get_queryset(self):
        qs = super().get_queryset()
        restaurant_id = self.request.query_params.get('restaurant_id')
        rating = self.request.query_params.get('rating')
        if restaurant_id:
            qs = qs.filter(restaurant_id=restaurant_id)
        if rating:
            qs = qs.filter(rating=rating)
        return qs

    def perform_create(self, serializer):
        user = self.request.user if self.request.user.is_authenticated else None
        serializer.save(author=user)

    def create(self, request, *args, **kwargs):
        many = isinstance(request.data, list)
        serializer = self.get_serializer(data=request.data, many=many)
        serializer.is_valid(raise_exception=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def partial_update(self, request, *args, **kwargs):
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        self.perform_update(serializer)
        return Response(serializer.data)

    def destroy(self, request, *args, **kwargs):
        ids = request.query_params.get('ids')
        if ids:
            ids_list = [int(pk) for pk in ids.split(',')]
            Review.objects.filter(pk__in=ids_list).delete()
            return Response(status=status.HTTP_204_NO_CONTENT)
        return super().destroy(request, *args, **kwargs)
