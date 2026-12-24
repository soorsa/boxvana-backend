from django.utils import timezone
from django.db import models
from django.utils.text import slugify
from authentication.models import User
import uuid

ORDER_STATUS = (
    ('Pending', 'Pending'),
    ('Confirmed', 'Confirmed'),
    ('On-route', 'On-route'),
    ('Delivered', 'Delivered'),
    ('Canceled', 'Canceled'),
    ('Completed', 'Completed'),
)
TAGS = (
    ('best seller','best seller'),
    ('hot', 'hot'),
    ('trending', 'trending'),
    ('new arrival', 'new arrival'),
)
STORE_APPROVAL_STATUS = (
    ('pending','pending'),
    ('approved', 'approved'),
    ('rejected', 'rejected'),
    ('banded', 'banded'),
)

PAYMENT_METHOD = (
    ('Paystack', 'Paystack'),
    ('Pay on Delivery', 'Pay on Delivery'),
    ('Bank Transfer', 'Bank Transfer'),
)

PROMO_TYPE = (
    ('offer', 'Offer'),
    ('discount', 'Percentage Off'),
    ('fixed', 'Fixed Amount Off'),
    ('free_gift', 'Free Gifts'),
    ('bogo', 'Buy One Get One'),
)
BANNER_ORIENTATION = (
    ('landscape', 'Landscape'),
    ('portrait', 'Portrait'),
)

class Store(models.Model):
    owner = models.OneToOneField(User, on_delete=models.CASCADE, related_name="shop")
    name = models.CharField(max_length=200)
    #  Stoore Location
    country = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    city = models.CharField(max_length=100)
    address = models.CharField(max_length=400)
    # Store Credentials
    user_nin = models.CharField(max_length=18)
    cac_no = models.CharField(max_length=20)
    image = models.ImageField(upload_to="store_image")
    status = models.CharField(max_length=100, choices=STORE_APPROVAL_STATUS, default="pending")

    @property
    def total_products(self):
        x = self.products.all().count()
        return x

    @property
    def total_staffs(self):
        x = self.staff.all().count()
        return x

    @property
    def __str__(self):
        return f"{self.name} store"

class StoreStaff(models.Model):
    store = models.ForeignKey(Store, on_delete=models.CASCADE, related_name="staff")
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="staff")
    role = models.CharField(max_length=20, default="staff")
    joined_at = models.DateField(auto_now_add=True)

class Category(models.Model):
    """Model definition for Category."""

    title = models.CharField(max_length=50)
    slug = models.SlugField(max_length=100, unique=True, blank=True, null=True)
    thumbnail = models.ImageField(upload_to='category_thumbnails', blank=True, null=True, default='cat_thumbnail.png')
    is_featured = models.BooleanField(default=False)

    class Meta:
        verbose_name = 'Category'
        verbose_name_plural = 'Categories'

    def save(self, *args, **kwargs):
        if not self.slug and self.title:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)

    @property
    def total_products(self):
        products = self.products.all()
        return products.count()

    def __str__(self):
        return self.title
    

class Events(models.Model):
    """Model definition for product events"""
    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=200, unique=True, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    thumbnail = models.ImageField(upload_to="events")
    type = models.CharField(max_length=100, default="discount")
    orientation = models.CharField(max_length=50, choices=BANNER_ORIENTATION, default="landscape")
    discount = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    is_active = models.BooleanField(default=True)
    start_date = models.DateTimeField(null=True, blank=True)
    end_date = models.DateTimeField(null=True, blank=True)

    class Meta:
        verbose_name = "Event"
        verbose_name_plural = "events"

    @property
    def total_products(self):
        products = self.products.all()
        return products.count()
    
    @property
    def is_live(self):
        now = timezone.now()
        if not self.is_active:
            return False
        if self.start_date and now < self.start_date:
            return False
        if self.end_date and now > self.end_date:
            return False
        return True
         

    def save(self, *args, **kwargs):
        if not self.slug and self.title:
            self.slug = slugify(self.title)
        super().save(*args, **kwargs)
        
    def __str__(self):
        return f"{self.title} Event"
     

class Product(models.Model):
    """Model definition for Product."""
    vendor = models.ForeignKey(Store, on_delete=models.CASCADE, related_name="products", blank=True, null=True)
    title = models.CharField(max_length=100)
    slug = models.SlugField(max_length=100, unique=True, blank=True, null=True)
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    tag = models.CharField(
        choices=TAGS,
        # default="Pending",
        max_length=50,
        blank=True,
        null=True
    )
    events = models.ManyToManyField(Events, related_name="products", blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0.00)
    description = models.TextField(blank=True, null=True)
    
    # Store features as a JSON array (e.g. ["Feature 1", "Feature 2"])
    features = models.JSONField(default=list, blank=True)
    thumbnail = models.ImageField(upload_to='product_thumbnail', blank=True, null=True, default='product.jpg')
    is_active = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def save(self, *args, **kwargs):
        if not self.slug and self.title:
            self.slug = self._unique_slug(slugify(self.title))
        super().save(*args, **kwargs)

    def _unique_slug(self, base):
        slug = base or "item"
        Model = type(self)
        i = 1
        # Only exclude yourself (matters on update)
        qs = Model.objects.filter(slug=slug)
        if self.pk:
            qs = qs.exclude(pk=self.pk)
        while qs.exists():
            i += 1
            slug = f"{base}-{i}"
            qs = Model.objects.filter(slug=slug)
            if self.pk:
                qs = qs.exclude(pk=self.pk)
        return slug
    
    def __str__(self):
        return self.title or f"Product #{self.id}"

class ProductImage(models.Model):
    """Allows multiple secondary gallery images per product."""
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='product_img')

    def __str__(self):
        return f"Image for {self.product.title}"
    
class ShippingAddress(models.Model):
    """Model for User shipping Address"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="shipping_addresses", blank=True, null=True)
    first_name = models.CharField(max_length=100, blank=True, null=True)
    last_name = models.CharField(max_length=100, blank=True, null=True)
    phone_number = models.CharField(max_length=20, blank=True, null=True)
    alt_phone_number = models.CharField(max_length=20, blank=True, null=True)
    email = models.EmailField(blank=True, null=True)
    country = models.CharField(max_length=100, blank=True, null=True)
    state = models.CharField(max_length=100, blank=True, null=True)
    town = models.CharField(max_length=100, blank=True, null=True)
    address = models.TextField(blank=True, null=True)

    def __str__(self):
        if not self.user:
            return f"{self.first_name} {self.last_name}(Guest) - Shipping Address"
        return f"{self.user} - Shipping Address"

    
class Order(models.Model):
    """Model definition for Order."""
    id = models.UUIDField(default=uuid.uuid4, primary_key=True, editable=False)
    shipping_address = models.ForeignKey(ShippingAddress, on_delete=models.SET_NULL, null=True, related_name="orders")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="orders", blank=True, null=True)
    total = models.DecimalField(max_digits=20, decimal_places=2, default=0.00)
    note = models.TextField(blank=True, null=True)    
    payment_method = models.CharField(
        default="Pay on Delivery",
        choices=PAYMENT_METHOD,
        max_length=100,
        blank=True,
        null=True
    )
    status = models.CharField(
        choices=ORDER_STATUS,
        default="Pending",
        max_length=50,
        blank=True,
        null=True
    )
    order_date = models.DateTimeField(auto_now_add=True)

    @property
    def total_items(self):
        order_items = self.items.all()
        value = sum([item.quantity for item in order_items])
        return value

    def __str__(self):
        return f'Order for {self.shipping_address}'


class OrderItem(models.Model):
    """Join model tracking ordered products with quantity and price snapshot."""
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    quantity = models.PositiveIntegerField(default=1)

    @property
    def amount(self):
        total = self.product.price * self.quantity
        return total
     
    def __str__(self):
        return f"{self.quantity}x {self.product.title if self.product else 'Deleted Product'}"
    
class Cart(models.Model):
	"""docstring for ClassName"""
	user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True, related_name="cart")

	def __str__(self):
		if self.user:
			first_name = self.user.first_name
			last_name = self.user.last_name
			fullname= f'{last_name} {first_name}'
		else:
			fullname = self.pk
		return f"{fullname}'s cart"

	@property
	def grandtotal(self):
		cartitems = self.cartitems.all()
		total = sum([item.subtotal for item in cartitems])
		return total
	
	@property
	def cartquantity(self):
		cartitems = self.cartitems.all()
		total = sum([item.quantity for item in cartitems])
		return total
	
class CartItems(models.Model):
	"""docstring for CartItem"""
	cart = models.ForeignKey(Cart, related_name='cartitems', on_delete=models.CASCADE, blank=True, null=True)
	product = models.ForeignKey(Product, on_delete=models.CASCADE)
	quantity = models.PositiveIntegerField(default=1)

	def __str__(self):
		return f"{ self.cart}'s cart {self.product} "
		
	@property
	def subtotal(self):
		total = self.quantity * self.product.price
		return total
     
class GiftItems(models.Model):
	"""docstring for CartItem"""
	event = models.ForeignKey(Product, related_name='gifts', on_delete=models.CASCADE, blank=True, null=True)
	product = models.ForeignKey(Product, on_delete=models.CASCADE)
	quantity = models.PositiveIntegerField(default=1)

	def __str__(self):
		return f"{ self.quantity} free {self.product}"
