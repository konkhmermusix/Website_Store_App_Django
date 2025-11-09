from django.db import models
from django.contrib.auth.models import User, Group
from ckeditor_uploader.fields import RichTextUploadingField
from django.db.models import Avg
from django.utils import timezone

# Create your models here.

# ---------------------
# Profile Model
# ---------------------
class Profile(models.Model):
    SEX_CHOICES = (
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    )

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    group = models.ForeignKey(Group, on_delete=models.SET_NULL, null=True, blank=True)
    image = models.ImageField(upload_to='profile_images/', default='default.png')
    sex = models.CharField(max_length=1, choices=SEX_CHOICES, default='O')
    dob = models.DateField(null=True, blank=True)
    bio = models.TextField(blank=True)
    status = models.BooleanField(default=True)

    def __str__(self):
        return self.user.username
    
# ---------------------
# ActivityLog Model
# ---------------------
class ActivityLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    action = models.CharField(max_length=255)
    timestamp = models.DateTimeField(auto_now_add=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} - {self.action}"

# ---------------------
# Category Model
# ---------------------
class Category(models.Model):
    name = models.CharField(max_length=255, verbose_name="Category Name")
    slug = models.SlugField(unique=True)
    image = models.ImageField(upload_to='uploads/categories/', null=True, blank=True)
    description = RichTextUploadingField()
    status = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name_plural = "Categories"

    def __str__(self):
        return self.name
    
# ---------------------
# Product Model
# ---------------------
class Product(models.Model):
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='products')
    name = models.CharField(max_length=255)
    slug = models.SlugField(unique=True)
    description = RichTextUploadingField()
    detail = RichTextUploadingField()
    original_price = models.DecimalField(max_digits=10, decimal_places=2)
    selling_price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='uploads/products/', null=True, blank=True)
    qty = models.PositiveIntegerField()
    status = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def average_rating(self):
        avg = self.reviews.aggregate(avg=Avg('rating'))['avg']
        if avg is None:
            return 0
        return round(avg, 0) 

# ---------------------
# Review Model
# ---------------------
class Review(models.Model):
    product = models.ForeignKey('Product', on_delete=models.CASCADE, related_name='reviews')
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    rating = models.PositiveIntegerField(default=5)  # e.g. from 1 to 5
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def __str__(self):
        return f'{self.product.name} - {self.rating} stars'

# ---------------------
# TblBanner Model
# ---------------------
class TblBanner(models.Model):
    title = models.CharField("Main Title", max_length=200)
    subtitle = models.CharField("Subtitle", max_length=200, blank=True, null=True)
    image = models.ImageField("Banner Image", upload_to='images/Banners/', null=True, blank=True)
    button_text = models.CharField("Button Text", max_length=50, default='Shop Now')
    link = models.URLField("Link URL", max_length=300, blank=True, null=True) 
    image_type = models.ForeignKey('ImageType', on_delete=models.SET_NULL, null=True, blank=True, related_name='banners')
    status = models.BooleanField(default=True)
    created_at = models.DateTimeField("Created At", auto_now_add=True)

    def __str__(self):
        return self.title or "Banner"

# ---------------------
# ImageType Model
# ---------------------
class ImageType(models.Model): 
    name = models.CharField("Image Type Name", max_length=200, null=True, blank=True)
    created_at = models.DateTimeField("Created At", auto_now_add=True)

    def __str__(self):          
        return self.name or "ImageType"

# ---------------------
# Image Model
# ---------------------
class Image(models.Model): 
    name = models.CharField("Image Name", max_length=200, null=True, blank=True)
    file = models.ImageField("Image File", upload_to='images/Dynamic/', null=True, blank=True)
    link = models.URLField("Image Link", max_length=300, null=True, blank=True)
    image_type = models.ForeignKey(ImageType, on_delete=models.SET_NULL, null=True, related_name='images')
    is_active = models.BooleanField("Active", default=True)
    created_at = models.DateTimeField("Created At", auto_now_add=True)

    def __str__(self):          
        return self.name or "Image"

# ---------------------
# Order Model
# ---------------------
class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)
    email = models.EmailField()
    phone = models.CharField(max_length=20)
    address = models.TextField()
    country = models.CharField(max_length=100, null=True, blank=True)
    state = models.CharField(max_length=100, null=True, blank=True)
    postal_code = models.CharField(max_length=20, null=True, blank=True)
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    note = models.TextField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_paid = models.BooleanField(default=False)

    def __str__(self):
        return f"Order #{self.id} - {self.first_name} {self.last_name}"

class SaleReport(models.Model):
    report_id = models.CharField(max_length=20, unique=True)
    # other fields like date, total, etc.

# ---------------------
# OrderItem Model
# ---------------------
class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name='items', on_delete=models.CASCADE )
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True)
    quantity = models.PositiveIntegerField(default=1)
    price = models.DecimalField(max_digits=10, decimal_places=2)  # price at time of purchase

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"

# ---------------------
# ShippingInfo Model
# ---------------------
class ShippingInfo(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=200)
    phone = models.CharField(max_length=20)
    email = models.EmailField()
    address = models.TextField()
    country = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20)

    def __str__(self):
        return f"Shipping for Order #{self.order.id}"

class PaymentMethod(models.Model):
    name = models.CharField(max_length=100, unique=True)
    qr_image = models.ImageField(upload_to='images/qr_codes/', null=True, blank=True)

    def __str__(self):
        return self.name

# ---------------------
# Payment Model
# ---------------------
class Payment(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE)
    payment_method = models.ForeignKey(PaymentMethod, on_delete=models.SET_NULL, null=True)
    paid = models.BooleanField(default=False)
    paid_at = models.DateTimeField(null=True, blank=True)
    transaction_id = models.CharField(max_length=100, null=True, blank=True)
    qr_image = models.ImageField(upload_to='images/payment_qrs/', null=True, blank=True)

    def __str__(self):
        return f"Payment for Order #{self.order.id}"


# ---------------------
# ContactMessage Model
# ---------------------
class ContactMessage(models.Model):
    fname = models.CharField(max_length=100)
    lname = models.CharField(max_length=100)
    email = models.EmailField()
    subject = models.CharField(max_length=200, blank=True)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.fname} {self.lname} - {self.subject}"

# ---------------------
# BranchLocation Model
# ---------------------   
class BranchLocation(models.Model):
    title = models.CharField(max_length=100)
    address = models.TextField()

    def __str__(self):
        return self.title
    
class Subscriber(models.Model):
    email = models.EmailField(unique=True)
    status = models.BooleanField(default=True)
    subscribed_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email

# ---------------------
# Feature Model
# ---------------------
class Feature(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    icon_class = models.CharField(max_length=100, blank=True)
    status = models.BooleanField(default=True)  # True = active, False = hidden
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

# ---------------------
# History Model
# ---------------------
class History(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    video_url = models.URLField(blank=True)
    image = models.ImageField(upload_to='histories/', blank=True)
    status = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

# ---------------------
# TeamMember Model
# ---------------------
class TeamMember(models.Model):
    name = models.CharField(max_length=100)
    position = models.CharField(max_length=100)
    image = models.ImageField(upload_to='team/', blank=True)
    bio = models.TextField(blank=True)
    status = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.position}"
    
class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=255)
    message = models.TextField()
    link = models.URLField(blank=True, null=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']
        
    def __str__(self):
        return f"{self.user.username} - {self.title}"