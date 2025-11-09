from django.contrib import admin
from django.utils.html import format_html
from django.utils.html import strip_tags
from .models import *
from django.contrib.auth.models import User, Group
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
# Register your models here.

admin.site.site_header = "ShopMax Admin Panel"
admin.site.site_title = "ShopMax Admin"
admin.site.index_title = "Welcome to ShopMax Dashboard"

class UserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_staff', 'display_groups')

    def display_groups(self, obj):
        return ", ".join([group.name for group in obj.groups.all()])
    display_groups.short_description = 'Groups'

admin.site.unregister(User)
admin.site.register(User, UserAdmin)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('id', 'category', 'name', 'slug', 'description', 'detail', 'original_price', 'selling_price', 'image_product', 'qty', 'status', 'created_at',)
    list_filter = ('status', 'category')
    search_fields = ('name', 'slug', 'description', 'detail')
    list_per_page = 10
    
    def image_product(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="40" style="border-radius:50%;" />', obj.image.url)
        return "No Image"

@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ["id", "product", "user", "rating", "comment"]
    search_fields = ["product"]
    list_per_page = 10

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "status"]
    list_per_page = 10
    
@admin.register(Feature)
class FeatureAdmin(admin.ModelAdmin):
    list_display = ["id", "title", "description", "icon_class", "status"]
    search_fields = ["title"]
    list_per_page = 10
    
@admin.register(History) 
class HistoryAdmin(admin.ModelAdmin):
    list_display = ["id", "title", "description", "video_url", "image", "status"]
    search_fields = ["title"]
    list_per_page = 10
    
@admin.register(TeamMember) 
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ["id", "name", "position", "image", "bio", "status"]
    search_fields = ["name"]
    list_per_page = 10
    
@admin.register(Subscriber)
class SubscriberAdmin(admin.ModelAdmin):
    list_display = ("id", "email", "status", "subscribed_at")
    search_fields = ["email"]
    list_per_page = 10

@admin.register(ContactMessage)
class ContactMessageAdmin(admin.ModelAdmin):
    list_display = ("id", "fname", "lname", "email", "subject", "message", "created_at")
    search_fields = ["email"]
    list_per_page = 10


@admin.register(BranchLocation)
class BranchLocationAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "address")
    search_fields = ["title"]
    list_per_page = 10
    
@admin.register(ImageType)
class ImageTypeAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'created_at')
    search_fields = ('name',)
    list_per_page = 10

@admin.register(Image)
class ImageAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'image_type', 'is_active', 'created_at')
    list_filter = ('image_type', 'is_active')
    search_fields = ('name',)
    list_per_page = 10

@admin.register(TblBanner)
class TblBannerAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'subtitle', 'image_bn', 'image_type', 'link', 'status', 'created_at')
    list_filter = ('image_type', 'status')
    search_fields = ('title', 'subtitle')
    list_per_page = 10

    def image_bn(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="40" style="border-radius:50%;" />', obj.image.url)
        return "No Image"
    
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'image_profile', 'sex', 'dob', 'bio', 'status') 
    list_filter = ('user', 'status')
    list_per_page = 10
    
    def image_profile(self, obj):
        if obj.image:
            return format_html('<img src="{}" width="40" style="border-radius:50%;" />', obj.image.url)
        return "No Image"

@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'payment_method', 'paid', 'paid_at', 'transaction_id', 'image_qr') 
    list_per_page = 10
    
    def image_qr(self, obj):
        if obj.qr_image:
            return format_html('<img src="{}" width="40" style="border-radius:50%;" />', obj.qr_image.url)
        return "No Image"
    
@admin.register(PaymentMethod)
class PaymentMethodAdmin(admin.ModelAdmin):
    list_display = ('id', 'name', 'image_qr')
    list_per_page = 10
    
    def image_qr(self, obj):
        if obj.qr_image:
            return format_html('<img src="{}" width="40" style="border-radius:50%;" />', obj.qr_image.url)
        return "No Image"

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'first_name', 'last_name', 'email', 'phone', 'address', 'country', 'state', 'postal_code', 'total_amount', 'note', 'is_paid', 'created_at') 
    list_filter = ('user', 'email', 'phone')
    search_fields = ('email', 'user', 'phone' )
    list_per_page = 10

@admin.register(OrderItem)
class OrderItemAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'product', 'quantity', 'price' ) 
    list_filter = ('order', 'price')
    list_per_page = 10
    
@admin.register(ShippingInfo)
class ShippingInfoAdmin(admin.ModelAdmin):
    list_display = ('id', 'order', 'full_name', 'phone', 'email', 'address', 'country', 'postal_code') 
    list_filter = ('order', 'email', 'phone')
    list_per_page = 10
