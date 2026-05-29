from rest_framework import serializers
from .models import Category, Restaurant, MenuItem, Order, OrderItem, Review


class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id', 'name', 'description']


class RestaurantSerializer(serializers.ModelSerializer):
    class Meta:
        model = Restaurant
        fields = ['id', 'name', 'address', 'phone', 'rating', 'is_open', 'created_at']
        read_only_fields = ['created_at']


class MenuItemSerializer(serializers.ModelSerializer):
    restaurant_name = serializers.StringRelatedField(source='restaurant', read_only=True)
    restaurant_id = serializers.PrimaryKeyRelatedField(
        queryset=Restaurant.objects.all(), source='restaurant', write_only=True
    )
    category_name = serializers.StringRelatedField(source='category', read_only=True)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(), source='category',
        write_only=True, allow_null=True, required=False
    )

    class Meta:
        model = MenuItem
        fields = [
            'id', 'restaurant_name', 'restaurant_id',
            'category_name', 'category_id',
            'name', 'description', 'price', 'weight_grams',
            'is_available', 'created_at',
        ]
        read_only_fields = ['created_at']


class OrderItemSerializer(serializers.ModelSerializer):
    menu_item_name = serializers.StringRelatedField(source='menu_item', read_only=True)
    menu_item_id = serializers.PrimaryKeyRelatedField(
        queryset=MenuItem.objects.all(), source='menu_item', write_only=True
    )

    class Meta:
        model = OrderItem
        fields = ['id', 'menu_item_name', 'menu_item_id', 'quantity', 'unit_price']


class OrderSerializer(serializers.ModelSerializer):
    items = OrderItemSerializer(many=True, read_only=True)
    restaurant_name = serializers.StringRelatedField(source='restaurant', read_only=True)
    restaurant_id = serializers.PrimaryKeyRelatedField(
        queryset=Restaurant.objects.all(), source='restaurant', write_only=True
    )
    customer_username = serializers.StringRelatedField(source='customer', read_only=True)

    class Meta:
        model = Order
        fields = [
            'id', 'customer_username', 'restaurant_name', 'restaurant_id',
            'delivery_address', 'status', 'total_price', 'comment',
            'items', 'created_at', 'updated_at',
        ]
        read_only_fields = ['customer_username', 'created_at', 'updated_at']


class ReviewSerializer(serializers.ModelSerializer):
    restaurant_name = serializers.StringRelatedField(source='restaurant', read_only=True)
    restaurant_id = serializers.PrimaryKeyRelatedField(
        queryset=Restaurant.objects.all(), source='restaurant', write_only=True
    )
    author_username = serializers.StringRelatedField(source='author', read_only=True)

    class Meta:
        model = Review
        fields = [
            'id', 'restaurant_name', 'restaurant_id',
            'author_username', 'rating', 'text', 'created_at',
        ]
        read_only_fields = ['author_username', 'created_at']
