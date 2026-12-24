from rest_framework import serializers
from .models import *
from authentication.serializers import UserSerializer

class CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Category
        fields = ['id','title','slug', 'thumbnail', 'is_featured', 'total_products']

class EventSerializer(serializers.ModelSerializer):
    class Meta:
        model = Events
        fields = ['id','title','slug', 'thumbnail', 'description', 'type', 'discount', 'orientation', 'is_active', 'total_products', 'is_live', 'start_date', 'end_date']

class ProductImageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ProductImage
        fields = ['id', 'image',]


class StoreSerializers(serializers.ModelSerializer):
    owner_data = UserSerializer(source="owner", read_only=True)

    class Meta:
        model = Store
        fields = [
            "owner",
            "owner_data",
            "name",
            "country",
            "state",
            "city",
            "address",
            "user_nin",
            "cac_no",
            "image",
            "status",
            "total_products",
            "total_staffs",
        ]
        read_only_fields =["owner_data", "total_products", "total_staffs"]


class ProductSerializer(serializers.ModelSerializer):
    # For reading (GET requests): returns the full category object
    category = CategorySerializer(read_only=True)
    vendor_data = StoreSerializers(source="vendor", read_only=True)
    # For writing (POST/PUT/PATCH requests): accepts the category's slug string
    category_slug = serializers.SlugRelatedField(
        queryset=Category.objects.all(),
        slug_field='slug',
        source='category', # Maps this input directly to the 'category' model field
        write_only=True
    )
    images = ProductImageSerializer(many=True, required=False)
    uploaded_images = serializers.ListField(
        child=serializers.ImageField(),
        write_only=True,
        required=False,
    )
    events_data = EventSerializer(source="events", many=True, required=False, read_only=True)

    class Meta:
        model = Product
        fields = [
            'id', 'title', 'slug', 'category', 'category_slug', 'tag', 'price', 'description',
            'features', 'thumbnail', 'images', 'uploaded_images', 'vendor', 'vendor_data',
            'is_active', 'created_at', 'updated_at', 'events', 'events_data',
        ]
        read_only_fields = ['slug', 'vendor_data', 'events_data']

    def create(self, validated_data):
        request = self.context["request"]
        store = getattr(request.user, "shop", None)
        if store is None:
            raise serializers.ValidationError("Only vendors with a store can create products.")
        vendor = request.user.shop
        files = validated_data.pop('uploaded_images', [])
        product = Product.objects.create(vendor=vendor, **validated_data)
        for i, f in enumerate(files):
            ProductImage.objects.create(product=product, image=f)
        return product     


class OrderItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        fields = ['id', 'product', 'quantity', 'amount']  # Adjust fields based on your actual OrderItem model
        read_only_fields = ['id']
class OrderItemReadSerializer(serializers.ModelSerializer):
    class Meta:
        model = OrderItem
        depth = 2
        fields = ['id', 'product', 'quantity', 'amount']  # Adjust fields based on your actual OrderItem model
        read_only_fields = ['id']

class OrderSerializer(serializers.ModelSerializer):
    # Optional: If you want to accept or return items nested within the order creation
    order_items = OrderItemSerializer(many=True, write_only=True, required=True)
    items = OrderItemReadSerializer(many=True, read_only=True)

    class Meta:
        model = Order
        fields = ['id', 'shipping_address','total', 'note', 'payment_method', 'status', 'order_date', 'order_items', 'items', 'total_items']
        read_only_fields = ['id', 'order_date', 'status', 'items']

    def validate_order_items(self, value):
            """
            Check that the order_items list is not empty.
            """
            if not value or len(value) == 0:
                raise serializers.ValidationError("An order must contain at least one item.")
            return value

    def create(self, validated_data):
        items_data = validated_data.pop('order_items', [])
        # Create the order instance
        order = Order.objects.create(**validated_data)
        
        # Create associated order items if your checkout payload provides them
        for item_data in items_data:
            OrderItem.objects.create(order=order, **item_data)
            
        return order

class CartItemSerializer(serializers.ModelSerializer):
    product = ProductSerializer(read_only=True)
    subtotal = serializers.SerializerMethodField()

    class Meta:
        model = CartItems
        fields = ["id", "product", "quantity", "subtotal"]

    def get_subtotal(self, obj):
        return obj.subtotal

class CartSerializer(serializers.ModelSerializer):
    cartitems = CartItemSerializer(many=True, read_only=True)
    grandtotal = serializers.ReadOnlyField()
    cartquantity = serializers.ReadOnlyField()

    class Meta:
        model = Cart
        fields = [
            "cart_id",
            "cartitems",
            "grandtotal",
            "cartquantity",
        ]

