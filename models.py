from django.db import models
from django.conf import settings


class Category(models.Model):
    """Категория блюд (пицца, суши, бургеры и т.д.)."""
    name = models.CharField(max_length=100, unique=True, verbose_name='Название')
    description = models.TextField(blank=True, verbose_name='Описание')

    class Meta:
        verbose_name = 'Категория'
        verbose_name_plural = 'Категории'

    def __str__(self):
        return self.name


class Restaurant(models.Model):
    """Ресторан / кафе, участвующее в сервисе доставки."""
    name = models.CharField(max_length=255, verbose_name='Название')
    address = models.CharField(max_length=500, verbose_name='Адрес')
    phone = models.CharField(max_length=20, blank=True, verbose_name='Телефон')
    rating = models.DecimalField(
        max_digits=3, decimal_places=2, default=0.00, verbose_name='Рейтинг'
    )
    is_open = models.BooleanField(default=True, verbose_name='Открыт')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата регистрации')

    class Meta:
        verbose_name = 'Ресторан'
        verbose_name_plural = 'Рестораны'

    def __str__(self):
        return self.name


class MenuItem(models.Model):
    """Позиция меню (блюдо), принадлежащая ресторану и категории."""
    restaurant = models.ForeignKey(
        Restaurant, on_delete=models.CASCADE,
        related_name='menu_items', verbose_name='Ресторан'
    )
    category = models.ForeignKey(
        Category, on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='menu_items', verbose_name='Категория'
    )
    name = models.CharField(max_length=255, verbose_name='Название блюда')
    description = models.TextField(blank=True, verbose_name='Описание')
    price = models.DecimalField(max_digits=8, decimal_places=2, verbose_name='Цена (руб.)')
    weight_grams = models.PositiveIntegerField(null=True, blank=True, verbose_name='Вес (г)')
    is_available = models.BooleanField(default=True, verbose_name='Доступно')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Позиция меню'
        verbose_name_plural = 'Позиции меню'

    def __str__(self):
        return f'{self.name} ({self.restaurant.name})'


class Order(models.Model):
    """Заказ клиента."""

    STATUS_CHOICES = [
        ('pending', 'Ожидает подтверждения'),
        ('confirmed', 'Подтверждён'),
        ('cooking', 'Готовится'),
        ('delivering', 'В пути'),
        ('delivered', 'Доставлен'),
        ('cancelled', 'Отменён'),
    ]

    customer = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='orders', verbose_name='Клиент'
    )
    restaurant = models.ForeignKey(
        Restaurant, on_delete=models.CASCADE,
        related_name='orders', verbose_name='Ресторан'
    )
    delivery_address = models.CharField(max_length=500, verbose_name='Адрес доставки')
    status = models.CharField(
        max_length=20, choices=STATUS_CHOICES, default='pending', verbose_name='Статус'
    )
    total_price = models.DecimalField(
        max_digits=10, decimal_places=2, default=0.00, verbose_name='Итоговая сумма'
    )
    comment = models.TextField(blank=True, verbose_name='Комментарий к заказу')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата оформления')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Последнее обновление')

    class Meta:
        verbose_name = 'Заказ'
        verbose_name_plural = 'Заказы'
        ordering = ['-created_at']

    def __str__(self):
        return f'Заказ #{self.pk} от {self.created_at.strftime("%d.%m.%Y %H:%M")}'


class OrderItem(models.Model):
    """Позиция в заказе (блюдо + количество)."""
    order = models.ForeignKey(
        Order, on_delete=models.CASCADE,
        related_name='items', verbose_name='Заказ'
    )
    menu_item = models.ForeignKey(
        MenuItem, on_delete=models.CASCADE,
        related_name='order_items', verbose_name='Блюдо'
    )
    quantity = models.PositiveIntegerField(default=1, verbose_name='Количество')
    unit_price = models.DecimalField(
        max_digits=8, decimal_places=2, verbose_name='Цена за единицу'
    )

    class Meta:
        verbose_name = 'Позиция заказа'
        verbose_name_plural = 'Позиции заказа'

    def __str__(self):
        return f'{self.menu_item.name} x{self.quantity}'


class Review(models.Model):
    """Отзыв клиента на ресторан."""
    restaurant = models.ForeignKey(
        Restaurant, on_delete=models.CASCADE,
        related_name='reviews', verbose_name='Ресторан'
    )
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True, blank=True,
        related_name='reviews', verbose_name='Автор'
    )
    rating = models.PositiveSmallIntegerField(
        default=5,
        verbose_name='Оценка (1–5)'
    )
    text = models.TextField(verbose_name='Текст отзыва')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата')

    class Meta:
        verbose_name = 'Отзыв'
        verbose_name_plural = 'Отзывы'

    def __str__(self):
        return f'Отзыв на {self.restaurant.name} (оценка {self.rating})'
