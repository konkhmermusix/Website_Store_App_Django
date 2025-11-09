from django.urls import path
from django.conf import settings
from django.conf.urls.static import static
from web import views as web_views

urlpatterns = [
    path('register/', web_views.register_view, name='register'),
    path('login/', web_views.login_view, name='login'),
    path('logout/', web_views.logout_view, name='logout'),
    path('dashboard/', web_views.dashboard_view, name='dashboard'),
    path('assign-permissions/', web_views.dashboard_view, name='assign-permissions'),
    path('dashboard/search/', web_views.search_view, name='search_all'),
    path('notification/read/<int:pk>/', web_views.mark_notification_read, name='mark_notification_read'),
    path('notification/<int:pk>/', web_views.notification_detail, name='notification_detail'),
    path('profile/', web_views.profile_view, name='profile'),
    path('setting/', web_views.setting_view, name='setting'),
    path('logout/', web_views.logout_view, name='logout'),
    
    #For Order
    path('listorder/', web_views.list_order, name='list_order'),
    path('order/view/<int:order_id>/', web_views.view_order, name='view_order'),
    path('order/edit/<int:order_id>/', web_views.edit_order, name='edit_order'),
    path('order/delete/<int:order_id>/', web_views.delete_order, name='delete_order'),

    
    #invoice
    path('invoices/', web_views.listinvoice, name='listinvoice'),
    path('invoice/<int:order_id>/', web_views.invoice_detail, name='invoice_detail'),

    # For Product
    path('products/', web_views.list_product, name='list_product'),
    path('products/add/', web_views.add_product, name='add_product'),
    path('products/restore/', web_views.restore_product, name='restore_product'),
    path('products/restore/<int:pk>/', web_views.restore_product_action, name='restore_product_action'),
    path('products/delete1/<int:pk>/', web_views.delete_product_permanent, name='delete_product_permanent'),
    path('products/edit/<int:pk>/', web_views.edit_product, name='edit_product'),
    path('products/delete/<int:pk>/', web_views.delete_product, name='delete_product'),
    path('products/view/<int:id>/', web_views.view_product, name='view_product'),
    
    # For Category
    path('category/', web_views.list_category, name='list_category'),
    path('category/add/', web_views.add_category, name='add_category'),
    path('category/restore/', web_views.restore_category, name='restore_category'),
    path('category/restore/<int:pk>/', web_views.restore_category_action, name='restore_category_action'),
    path('category/delete1/<int:pk>/', web_views.delete_category_permanent, name='delete_category_permanent'),
    path('category/edit/<int:pk>/', web_views.edit_category, name='edit_category'),
    path('category/delete/<int:pk>/', web_views.delete_category, name='delete_category'),
    path('category/view/<int:id>/', web_views.view_category, name='view_category'),
    
    # For Info
    path('about/', web_views.list_about, name='listabout'),
    path('team/edit/<int:pk>/', web_views.edit_team_member, name='edit_team_member'),
    path('listcontact/', web_views.list_contact, name='listcontact'),

    # Report
    path('salereports/', web_views.sale_reports, name='sale_reports'),
    path('customerreport/', web_views.customer_report, name='customer_report'),
    path('customers/', web_views.customer_list, name='customer_list'),

    # User
    path('admin-users/', web_views.admin_user_list, name='admin_user_list'),
    path('admin-user/update/<int:user_id>/', web_views.update_admin_user, name='update_admin_user'),
    path('admin-user/users/delete/<int:user_id>/', web_views.delete_user, name='delete_user'),
    path('roles-permissions/', web_views.roles_permissions_view, name='roles_permissions'),
    # path('roles-permissions/edit/<int:group_id>/', web_views.edit_group, name='edit_group'),
    # path('roles-permissions/delete/<int:group_id>/', web_views.delete_group, name='delete_group'),
    path('activity-logs/', web_views.activity_logs_view, name='activity_logs'),
    
    
    
    # urls សម្រាប់ ទំព័រ
    path('register/user/', web_views.user_register_view, name='register_user'),
    path('login/user/', web_views.user_login_view, name='login_user'),
    path('logout/user/', web_views.user_logout_view, name='logout_user'),
    path('profile/user/', web_views.profile_user, name='profile_user'),
    path('setting/user/profile/', web_views.setting_user, name='setting_user'),
    
    path('', web_views.homepage, name='home'),
    path('homepage/', web_views.homepage, name='homepage'),
    path('shortcategory/<int:id>/', web_views.shop_by_category, name='shop_by_category'),
    path('search/', web_views.search_product, name='search_product'),
    path('shop/', web_views.shop, name='shop'),
    path('detail/<int:id>/', web_views.detail, name='detail'),
    path('cart/', web_views.cart, name='cart'),
    path('cart/add/<int:id>/', web_views.add_to_cart, name='add_to_cart'),
    path('cart/remove/<int:id>/', web_views.remove_from_cart, name='remove_from_cart'),
    path('cart/update/', web_views.update_cart, name='update_cart'),
    path('cart/', web_views.cart, name='cart'),
    path('checkout/', web_views.checkout, name='checkout'),
    path('myorders/', web_views.user_order_history, name='user_order_history'),
    path('myorders/<int:order_id>/', web_views.user_order_detail, name='user_order_detail'),
    path('thankyou/', web_views.thankyou, name='thankyou'),
    path('catalogue/', web_views.catalogue, name='catalogue'),
    path('newarrival/', web_views.newarrival, name='newarrival'),
    path('contact/', web_views.contact, name='contact'),
    path('subscribe/', web_views.subscribe, name='subscribe'),
    path('aboutus/', web_views.aboutus, name='aboutus'),
]

urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
