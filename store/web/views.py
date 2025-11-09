import random
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, render, redirect
from django.contrib.auth import login, logout, authenticate, update_session_auth_hash
from .forms import *
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.decorators import login_required, permission_required
from .models import *
from django.contrib.auth.models import User, Group, Permission
from django.contrib import messages 
from django.db.models import *
from django.utils.timezone import *  
from django.views.decorators.csrf import csrf_exempt 
from django.core.paginator import Paginator 
from datetime import timedelta 
from django.utils import timezone 
from django.contrib.auth.hashers import make_password
from django.db.models import Q
# សម្រាប់គ្រប់គ្រងទិន្នន័យ For management data admin panel

def register_view(request):
    if request.method == 'POST':
        username = request.POST.get("username")
        email = request.POST.get("email")
        password1 = request.POST.get("password1")
        password2 = request.POST.get("password2")

        if password1 != password2:
            messages.error(request, "Passwords do not match.")
            return redirect('register')

        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
            return redirect('register')

        user = User.objects.create(
            username=username,
            email=email,
            password=make_password(password1)
        )

        # ✅ បន្ថែមទៅ group Admin
        admin_group, created = Group.objects.get_or_create(name='Admin')
        user.groups.add(admin_group)

        messages.success(request, "Admin account created successfully.")
        return redirect('login')

    return render(request, 'backend/auth/register.html')

def login_view(request):
    if request.method == 'POST':
        username = request.POST.get("username")
        password = request.POST.get("password")
        user = authenticate(request, username=username, password=password)

        if user is not None:
            if user.groups.filter(name='Admin').exists():
                # ✅ បើមិនមាន is_staff ទេ ដាក់ស្វ័យប្រវត្តិ
                if not user.is_staff:
                    user.is_staff = True
                    user.save()

                login(request, user)
                return redirect('dashboard')
            else:
                messages.error(request, "Only Admins are allowed to log in.")
                return redirect('login')
        else:
            messages.error(request, "Invalid username or password.")
            return redirect('login')

    return render(request, 'backend/auth/login.html')

@login_required(login_url='login')
def logout_view(request):
    logout(request)
    return redirect('login')

@login_required(login_url='login')
def dashboard_view(request):
        
    today = now().date()
    order_today = Order.objects.filter(created_at__date=today,is_paid=True).count()
    total_orders_check = Order.objects.filter(is_paid=False).count() 
    total_products_sold = OrderItem.objects.filter(order__is_paid=True).aggregate(total_qty=Sum('quantity'))['total_qty'] or 0
    total_revenue_today = Order.objects.filter(is_paid=True,created_at__date=today).aggregate(total=Sum('total_amount'))['total'] or 0
    total_customers = Order.objects.values('email').distinct().count()
    total_customers = User.objects.filter(is_active=True).count()
    users_logged_in_today = User.objects.filter(last_login__date=today).count()
    total_users = User.objects.filter(is_staff=False).all().count()
    total_subscribe = Subscriber.objects.all().count()
    total_productporst = Product.objects.all().count()
    order_count = Order.objects.filter(is_paid=True).count()
    total_revenue = Order.objects.filter(is_paid=True).aggregate(total=Sum('total_amount'))['total'] or 0
    
    if request.headers.get('x-requested-with') == 'XMLHttpRequest' and request.GET.get('chart') == 'sales_overview':
        days = int(request.GET.get('days', 30))
        start_date = now().date() - timedelta(days=days)

        data = (
            OrderItem.objects
            .filter(order__is_paid=True, order__created_at__date__gte=start_date)
            .values('product__category__name')
            .annotate(total_sold=Sum('quantity'))
            .order_by('-total_sold')
        )

        labels = [d['product__category__name'] for d in data]
        values = [d['total_sold'] for d in data]

        return JsonResponse({'labels': labels, 'values': values})
        
    start_of_month = today.replace(day=1)
    start_of_last_month = (start_of_month - timedelta(days=1)).replace(day=1)
    current_month_revenue = Order.objects.filter(is_paid=True,created_at__gte=start_of_month).aggregate(total=Sum('total_amount'))['total'] or 0
    last_month_revenue = Order.objects.filter(is_paid=True,created_at__gte=start_of_last_month,created_at__lt=start_of_month).aggregate(total=Sum('total_amount'))['total'] or 0
    growth = 0
    if last_month_revenue > 0:
        growth = ((current_month_revenue - last_month_revenue) / last_month_revenue) * 100
        
    top_products = (OrderItem.objects.filter(order__is_paid=True, product__isnull=False).values('product').annotate(total_quantity=Sum('quantity'),name=Sum('product__name'),image=Sum('product__image')).order_by('-total_quantity')[:5])

    top_product_objects = []
    for item in top_products:
        try:
            product = Product.objects.get(id=item['product'])
            top_product_objects.append({
                'id': product.id,
                'name': product.name,
                'image': product.image.url if product.image else None,
                'selling_price': product.selling_price,  # ✅ Optional
                'description': product.description,      # ✅ Optional
                'total_quantity': item['total_quantity']
            })
        except Product.DoesNotExist:
            continue

    top_reviews = (Product.objects.filter(status=True).annotate(avg_rating=Avg('reviews__rating')).order_by('-avg_rating')[:5])
    
    context = {
        'today' : today,
        'order_today' : order_today,
        'total_orders_check': total_orders_check,
        'total_products_sold': total_products_sold,
        'total_customers': total_customers,
        'total_revenue_today' : total_revenue_today,
        'top_products': top_product_objects,
        'top_reviews': top_reviews,
        'users_logged_in_today' : users_logged_in_today,
        'total_users' : total_users,
        'total_subscribe' : total_subscribe,
        'total_productporst' : total_productporst,
        'order_count': order_count,
        'total_revenue': total_revenue,
        'growth': round(growth, 2),
        'page_title' : 'Dashboard',
    }
    
    return render(request, 'backend/pages/home/home.html', context)

@login_required(login_url='login')
def search_view(request):
    query = request.GET.get('query', '')

    orders = Order.objects.select_related('payment__payment_method')
    products = Product.objects.select_related('category')

    if query:
        orders = orders.filter(
            Q(first_name__icontains=query) |
            Q(last_name__icontains=query) |
            Q(email__icontains=query) |
            Q(phone__icontains=query) |
            Q(payment__transaction_id__icontains=query) |
            Q(payment__payment_method__name__icontains=query)
        )

        products = products.filter(
            Q(name__icontains=query) |
            Q(slug__icontains=query) |
            Q(selling_price__icontains=query) |
            Q(description__icontains=query) |
            Q(category__name__icontains=query)
        )
    context = {
        'query': query,
        'orders': orders,
        'products': products,
        'page_title' : 'Search',
    }
    return render(request, 'backend/pages/searchs/search.html', context)

@login_required(login_url='login')
def mark_notification_read(request, pk):
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    notification.is_read = True
    notification.save()
    return redirect(notification.link or '/')

@login_required
def notification_detail(request, pk):
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    
    if not notification.is_read:
        notification.is_read = True
        notification.save()
    
    context = {
        'notification': notification,
        'page_title' : 'Notification'
    }
    return render(request, 'backend/pages/info/notification_detail.html', context)

@login_required(login_url='login')
def profile_view(request):
    user = request.user
    profile = get_object_or_404(Profile, user=user)

    if request.method == 'POST':
        user_form = UserForm(request.POST, instance=user)
        profile_form = ProfileForm(request.POST, request.FILES, instance=profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile')  # stay on profile page
        else:
            messages.error(request, 'Please correct the errors below.')
    else:
        user_form = UserForm(instance=user)
        profile_form = ProfileForm(instance=profile)

    context = {
        'profile': profile,
        'user_form': user_form,
        'profile_form': profile_form,
        'page_title': 'Profile'
    }
    return render(request, 'backend/pages/profiles/profile.html', context)

@login_required(login_url='login')
def setting_view(request):
    user = request.user
    profile = user.profile

    if request.method == 'POST':
        if 'change_password' in request.POST:
            password_form = PasswordChangeForm(user, request.POST)
            user_form = UserForm(instance=user)  # make sure exists
            profile_form = ProfileForm(instance=profile)

            if password_form.is_valid():
                user = password_form.save()
                update_session_auth_hash(request, user)
                messages.success(request, 'Password changed successfully!')
                return redirect('setting')
            else:
                messages.error(request, 'Please fix the password errors below.')

        else:
            user_form = UserForm(request.POST, instance=user)
            profile_form = ProfileForm(request.POST, request.FILES, instance=profile)
            password_form = PasswordChangeForm(user)

            if user_form.is_valid() and profile_form.is_valid():
                user_form.save()
                profile_form.save()
                messages.success(request, 'Profile updated successfully!')
                return redirect('setting')
            else:
                messages.error(request, 'Please correct the profile errors below.')

    else:
        user_form = UserForm(instance=user)
        profile_form = ProfileForm(instance=profile)
        password_form = PasswordChangeForm(user)

    return render(request, 'backend/pages/profiles/setting.html', {
        'user_form': user_form,
        'profile_form': profile_form,
        'password_form': password_form,
        'page_title' : 'Settings'
    })

@login_required(login_url='login')
def list_order(request):
    
    recent_orders = Order.objects.order_by('-created_at').all()
    
    context = {
        
        'recent_orders' : recent_orders,
        'page_title': 'View Order',
    }
    return render(request, 'backend/pages/orders/listorder.html', context)

@login_required(login_url='login')
def view_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    items = OrderItem.objects.filter(order=order)
    shipping = ShippingInfo.objects.filter(order=order).first()
    payment = Payment.objects.filter(order=order).first()

    context = {
        'order': order,
        'items': items,
        'shipping': shipping,
        'payment': payment,
        'page_title': f"Order #{order.id} Detail",
    }
    return render(request, 'backend/pages/orders/vieworder.html', context)

@login_required(login_url='login')
@csrf_exempt
def edit_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    shipping = ShippingInfo.objects.filter(order=order).first()
    payment = Payment.objects.filter(order=order).first()
    items = OrderItem.objects.filter(order=order)

    if request.method == 'POST':
        order.first_name = request.POST.get('first_name')
        order.last_name = request.POST.get('last_name')
        order.email = request.POST.get('email')
        order.phone = request.POST.get('phone')
        order.address = request.POST.get('address')
        order.country = request.POST.get('country')
        order.state = request.POST.get('state')
        order.postal_code = request.POST.get('postal_code')
        order.note = request.POST.get('note')
        order.is_paid = bool(request.POST.get('is_paid'))
        order.save()

        if shipping:
            shipping.full_name = f"{order.first_name} {order.last_name}"
            shipping.phone = order.phone
            shipping.email = order.email
            shipping.address = order.address
            shipping.country = order.country
            shipping.postal_code = order.postal_code
            shipping.save()
            
        if payment:
            method_name = request.POST.get('payment_method')
            try:
                method_instance = PaymentMethod.objects.get(name=method_name)
                payment.payment_method = method_instance
            except PaymentMethod.DoesNotExist:
                messages.error(request, f"Payment method '{method_name}' not found.")
                return redirect('edit_order', order_id=order.id)

            new_qr = request.FILES.get('qr_image')
            if new_qr:
                payment.qr_image = new_qr
            payment.paid = order.is_paid
            payment.save()


        return redirect('list_order')
    
    context = {
        'order': order,
        'shipping': shipping,
        'payment': payment,
        'items': items,
        'payment_methods': PaymentMethod.objects.all(),  # បញ្ជូនទៅ template
        'page_title': 'Edit Order',
    }

    return render(request, 'backend/pages/orders/editorder.html', context)

@login_required(login_url='login')
def delete_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    order.delete()
    return redirect('list_order')

@login_required(login_url='login')
def listinvoice(request):
    orders = Order.objects.filter(is_paid=True).order_by('-created_at').all()
    
    context = {
        'orders': orders,
        'page_title' : 'List Invoice'
    }
    return render(request, 'backend/pages/invoices/all_invoice.html', context)

@login_required(login_url='login')
def invoice_detail(request, order_id):
    order = get_object_or_404(Order, pk=order_id)
    items = order.items.all()
    for item in items:
        item.subtotal = item.price * item.quantity

    try:
        shipping = order.shippinginfo
    except ShippingInfo.DoesNotExist:
        shipping = None
    try:
        payment = order.payment
    except Payment.DoesNotExist:
        payment = None

    context = {
        'order': order,
        'items': items,
        'shipping': shipping,
        'payment': payment,
        'page_title' : 'Invoice Detail'
    }
    return render(request, 'backend/pages/invoices/invoice_detail.html', context)

@login_required(login_url='login')
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('list_product') 
    else:
        form = ProductForm()
        
    context = {
        'form': form,
        'page_title': 'Add Product',
    }
    return render(request, 'backend/pages/products/add_product.html', context)

@login_required(login_url='login')
def list_product(request):
    products = Product.objects.filter(status=True, category__status=True)
    context = {
        'products': products,
        'page_title': 'List Product',
    }
    return render(request, 'backend/pages/products/list_product.html', context)

@login_required(login_url='login')
def restore_product(request):
    products = Product.objects.filter(status=False)
    context = {
        'products': products,
        'page_title': 'Restore Product',
    }
    return render(request, 'backend/pages/products/restore_product.html', context)

@login_required(login_url='login')
def restore_product_action(request, pk):
    if request.method == 'POST':
        product = get_object_or_404(Product, pk=pk, status=False)
        product.status = True
        product.save()
    return redirect('restore_product')

@login_required(login_url='login')
def delete_product_permanent(request, pk):
    if request.method == 'POST':
        product = get_object_or_404(Product, pk=pk, status=False)
        product.delete()
    return redirect('restore_product')

@login_required(login_url='login')
def edit_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    
    
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            return redirect('list_product')
    else:
        form = ProductForm(instance=product)
    context = {
            'form': form,
            'product': product,
            'page_title': 'Edit Product',
        }
    return render(request, 'backend/pages/products/edit_product.html', context)

@login_required(login_url='login')
def delete_product(request, pk):
    product = get_object_or_404(Product, pk=pk)
    product.status = False 
    product.save()
    return redirect('list_product')

@login_required(login_url='login')
def view_product(request, id):
    product = get_object_or_404(Product, id=id)
    return render(request, 'backend/pages/products/view_product.html', {
        'product': product,
        'page_title': f"View - {product.name}"
    })

@login_required(login_url='login')
def add_category(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('list_category')
    else:
        form = CategoryForm()

    context = {
        'form': form,
        'page_title': 'Add Category',
    }
    return render(request, 'backend/pages/categories/add_category.html', context)

@login_required(login_url='login')
def list_category(request):
    categories = Category.objects.filter(status=True)

    context = {
        'categories': categories,
        'page_title': 'List Category',
    }
    return render(request, 'backend/pages/categories/list_category.html', context)

@login_required(login_url='login')
def restore_category(request):
    categories = Category.objects.filter(status=False)
    context = {
        'categories': categories,
        'page_title': 'Restore Category',
    }
    return render(request, 'backend/pages/categories/restore_category.html', context)

@login_required(login_url='login')
def restore_category_action(request, pk):
    if request.method == 'POST':
        category = get_object_or_404(Category, pk=pk, status=False)
        category.status = True
        category.save()
    return redirect('restore_category')

@login_required(login_url='login')
def delete_category_permanent(request, pk):
    if request.method == 'POST':
        category = get_object_or_404(Category, pk=pk, status=False)
        category.delete()
    return redirect('restore_category')

@login_required(login_url='login')
def edit_category(request, pk):
    category = get_object_or_404(Category, pk=pk)
    
    
    if request.method == 'POST':
        form = CategoryForm(request.POST, request.FILES, instance=category)
        if form.is_valid():
            form.save()
            return redirect('list_category')
    else:
        form = CategoryForm(instance=category)
    context = {
            'form': form,
            'category': category,
            'page_title': 'Edit Category',
        }
    return render(request, 'backend/pages/categories/edit_category.html', context)

@login_required
def delete_category(request, pk):
    category = get_object_or_404(Category, pk=pk)
    category.status = False 
    category.save()
    return redirect('list_category')

@login_required(login_url='login')
def view_category(request, id):
    category = get_object_or_404(Category, id=id)
    return render(request, 'backend/pages/categories/view_category.html', {
        'category': category,
        'page_title': f"View - {category.name}"
    })

@login_required(login_url='login')
def list_about(request):
    members = TeamMember.objects.all().order_by('-created_at')
    form = TeamMemberForm()

    if request.method == 'POST':
        form = TeamMemberForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('listabout') 

    context = {
        'members': members,
        'form': form,
        'page_title' : 'About'
    }
    return render(request, 'backend/pages/info/listabout.html', context)

@login_required(login_url='login')
def list_contact(request):
    contacts = ContactMessage.objects.all().order_by('-created_at')
    
    context = {
        
        'contacts': contacts,
        'page_title' : 'Contact'
    } 
    return render(request, 'backend/pages/info/list_contact.html', context)

@login_required(login_url='login')
def list_edit_view(request, pk):
    member = get_object_or_404(TeamMember, pk=pk)
    form = TeamMemberForm(request.POST or None, request.FILES or None, instance=member)
    if form.is_valid():
        form.save()
        return redirect('listabout') 
    return render(request, 'backend/pages/info/edit_about.html', {'form': form, 'member': member})

@login_required(login_url='login')
def edit_team_member(request, pk):
    member = get_object_or_404(TeamMember, pk=pk)
    if request.method == 'POST':
        form = TeamMemberForm(request.POST, request.FILES, instance=member)
        if form.is_valid():
            form.save()
    return redirect('listabout')

@login_required(login_url='login')
def sale_reports(request):
    start = request.GET.get('start')
    end = request.GET.get('end')
    
    orders = Order.objects.prefetch_related('payment')
    if start and end:
        orders = orders.filter(created_at__date__range=(start, end))
        
    range_filter = request.GET.get('range')
    orders = Order.objects.prefetch_related('payment')

    if range_filter == 'day':
        today = now().date()
        orders = orders.filter(created_at__date=today)
    elif range_filter == 'week':
        week_ago = now() - timedelta(days=7)
        orders = orders.filter(created_at__gte=week_ago)
    elif range_filter == 'month':
        month_ago = now() - timedelta(days=30)
        orders = orders.filter(created_at__gte=month_ago)
    
    context = {
        'orders': orders,
        'invoice_number': f"{now().strftime('%Y%m%d')}-{random.randint(1,999)}",
        'today': now(),
        'now': timezone.now(),
        'page_title' : 'Sale Report',
        'invoice_number': random.randint(1, 9999)
    }
    return render(request, 'backend/pages/reports/sale_report.html', context)

@login_required(login_url='login')
def customer_report(request):
    
    range_filter = request.GET.get('range')
    users = User.objects.filter(profile__isnull=False)

    if range_filter == 'day':
        date_from = now().date()
    elif range_filter == 'week':
        date_from = now().date() - timedelta(days=7)
    elif range_filter == 'month':
        date_from = now().date() - timedelta(days=30)
    else:
        date_from = None

    if date_from:
        users = users.annotate(
            total_orders=Count('order', filter=Q(order__created_at__date__gte=date_from)),
            total_spent=Sum('order__total_amount', filter=Q(order__created_at__date__gte=date_from))
        ).filter(total_orders__gt=0).order_by('-total_spent')
    else:
        users = users.annotate(
            total_orders=Count('order'),
            total_spent=Sum('order__total_amount')
        ).filter(total_orders__gt=0).order_by('-total_spent')  # <- បន្ថែម

    # (optional) only keep profiles of those top customers
    profiles = Profile.objects.select_related('user').filter(user__in=users).order_by('user__username')

    context = {
        'profiles': profiles,
        'top_customers': users,
        'today': now(),
        'page_title': 'Customer Report',
        'invoice_number': random.randint(1000, 9999)
    }
    return render(request, 'backend/pages/reports/customer_report.html', context)

@login_required(login_url='login')
def customer_list(request):
    customer_group = Group.objects.get(name='Customer')
    customers = User.objects.filter(groups=customer_group).select_related('profile')
    
    context = {
        'customers' : customers,
        'page_title' : 'Customer List'
    }
    return render(request, 'backend/pages/customers/customer_list.html', context)

@login_required(login_url='login')
def admin_user_list(request):
    users = User.objects.filter(groups__name='Admin')
    
    context = {
        'users': users,
        'page_title': 'Admin User'
    }
    return render(request, 'backend/pages/users/admin_user_list.html', context)

@login_required(login_url='login')
def update_admin_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    if request.method == 'POST':
        user.username = request.POST.get('username')
        user.email = request.POST.get('email')
        user.first_name = request.POST.get('first_name')
        user.last_name = request.POST.get('last_name')
        user.save()
        messages.success(request, 'User updated successfully.')
    return redirect('admin_user_list')

@login_required(login_url='login')
def delete_user(request, user_id):
    user = get_object_or_404(User, id=user_id)
    user.delete()
    messages.success(request, "User deleted successfully.")
    return redirect('admin_user_list')  # or wherever your user list is

@login_required(login_url='login')
def roles_permissions(request):
    roles = Group.objects.all()
    permissions = Permission.objects.all()
    
    context = {
        'roles': roles,
        'permissions': permissions,
        'page_title': ''
    }
    return render(request, 'backend/pages/users/roles_permissions.html', context)

@login_required(login_url='login')
def roles_permissions_view(request):
    if request.method == 'POST':
        group_name = request.POST.get('group_name')
        perm_ids = request.POST.getlist('permissions')

        if Group.objects.filter(name=group_name).exists():
            messages.error(request, "Group already exists.")
        else:
            group = Group.objects.create(name=group_name)
            group.permissions.set(perm_ids)
            group.save()
            messages.success(request, "Role created successfully.")

        return redirect('roles_permissions')

    groups = Group.objects.all()
    permissions = Permission.objects.all()

    return render(request, 'backend/pages/users/roles_permissions.html', {
        'groups': groups,
        'permissions': permissions,
        'page_title': 'Rols Permissions'
    })

@login_required(login_url='login')
def activity_logs_view(request):
    logs = ActivityLog.objects.select_related('user').order_by('-timestamp')
    
    context = {
        'logs': logs,
        'page_title': 'User_Ativity'
    }
    return render(request, 'backend/pages/users/activity_logs.html', context)

@login_required(login_url='login')  
def log_activity(request, action):
    ip = request.META.get('REMOTE_ADDR')
    ActivityLog.objects.create(
        user=request.user,
        action=action,
        timestamp=now(),
        ip_address=ip
    )


# សម្រាប់បង្ហាញទិន្នន័យក្នុងគេហទំព័រ Show for data in website

def is_customer(user):
    return user.groups.filter(name='Customer').exists()
    
def user_register_view(request):
    if request.method == 'POST':
        user_form = UserRegisterForm(request.POST)
        profile_form = ProfileForm(request.POST, request.FILES)

        if user_form.is_valid() and profile_form.is_valid():
            user = user_form.save(commit=False)
            user.set_password(user_form.cleaned_data['password1'])
            user.save()
            
            customer_group, created = Group.objects.get_or_create(name='Customer')
            user.groups.add(customer_group)

            profile = user.profile  # <- already created
            profile.sex = profile_form.cleaned_data['sex']
            profile.dob = profile_form.cleaned_data['dob']
            profile.bio = profile_form.cleaned_data['bio']
            profile.image = profile_form.cleaned_data['image']
            profile.save()

            messages.success(request, 'Registered successfully!')
            return redirect('login_user')
    else:
        user_form = UserRegisterForm()
        profile_form = ProfileForm()

    return render(request, 'frontend/auth/register.html', {
        'user_form': user_form,
        'profile_form': profile_form,
    })

def user_login_view(request):
    if request.method == 'POST':
        uname = request.POST.get('username')
        pwd = request.POST.get('password')
        user = authenticate(request, username=uname, password=pwd)
        if user:
            login(request, user)
            log_activity(request, "User Logged In")
            return redirect('homepage')
        else:
            messages.error(request, "Invalid credentials")
            return redirect('login_user')
    return render(request, 'frontend/auth/login.html')

@login_required(login_url='login_user')
def user_logout_view(request):
    logout(request)
    return redirect('homepage')

@login_required(login_url='login_user')
def profile_user(request):
    profile = request.user.profile

    context = {
        'profile': profile,
        'user': request.user,
        'page_title': 'Profile'
    }
    
    return render(request, 'frontend/pages/profile.html', context)

@login_required(login_url='login_user')
def setting_user(request):
    user = request.user
    profile = user.profile

    if request.method == 'POST':
        u_form = UserEditForm(request.POST, instance=user)
        p_form = UserProfileForm(request.POST, request.FILES, instance=profile)

        if u_form.is_valid() and p_form.is_valid():
            u_form.save()
            p_form.save()
            messages.success(request, 'Your profile has been updated successfully!')
            return redirect('setting_user')
        else:
            messages.error(request, 'Please fix the errors below.')
    else:
        u_form = UserEditForm(instance=user)
        p_form = UserProfileForm(instance=profile)

    context = {
        'u_form': u_form,
        'p_form': p_form,
        'page_title': 'Settings'
    }
    return render(request, 'frontend/pages/setting.html', context)

def homepage(request):
    
    categories = Category.objects.filter(status=True).annotate(product_count=Count('products'))[:4]
    products = Product.objects.filter(status=True, category__status=True).annotate(avg_rating=Avg('reviews__rating')).order_by('-avg_rating', '-created_at')[:9]
    most_rateds = Product.objects.filter(status=True, category__status=True).annotate(avg_rating=Avg('reviews__rating')).order_by('-avg_rating')[:6]
    
    banner = TblBanner.objects.filter(
        status=True,
        image_type__name="FooterHome"
    ).distinct().order_by('-created_at')[:10]
    
    context = {
        'products': products,
        'most_rateds': most_rateds,
        'categories': categories,
        'banner' : banner,
        'page_title': 'Home',
        'stars': range(1, 6),
    }
    return render(request, 'frontend/pages/home.html', context)

def search_product(request):
    query = request.GET.get('q', '')
    category_id = request.GET.get('category')
    sort = request.GET.get('sort')

    # Start with base query
    products_qs = Product.objects.filter(
        name__icontains=query,
        status=True,
        category__status=True
    )

    # Filter by category if provided
    if category_id:
        products_qs = products_qs.filter(category_id=category_id)

    # Sort
    if sort == 'name_asc':
        products_qs = products_qs.order_by('name')
    elif sort == 'name_desc':
        products_qs = products_qs.order_by('-name')
    elif sort == 'price_low':
        products_qs = products_qs.order_by('selling_price')
    elif sort == 'price_high':
        products_qs = products_qs.order_by('-selling_price')
    else:
        products_qs = products_qs.order_by('-created_at')

    # Annotate average rating
    products_qs = products_qs.annotate(avg_rating=Avg('reviews__rating'))

    # Pagination
    paginator = Paginator(products_qs, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    similar_products = []

    if products_qs.exists():
        first_product = products_qs.first()
        similar_products = Product.objects.filter(category=first_product.category,status=True).exclude(id=first_product.id)[:6] 

    # Categories for filters
    categories = Category.objects.filter(status=True).annotate(product_count=Count('products'))[:4]

    context = {
        'query': query,
        'products': page_obj.object_list,
        'page_obj': page_obj,
        'paginator': paginator,
        'current_page': page_obj.number,
        'is_paginated': page_obj.has_other_pages(),
        'lastcategory': categories,
        'productsreference': products_qs,
        'similar_products': similar_products,
        'categories': categories,
        'categories_blog': categories,
        'page_title': 'Search Product',
    }
    return render(request, 'frontend/pages/search_result.html', context)

def shop(request):
    category_id = request.GET.get('category')
    
    sort = request.GET.get('sort')
    products_qs = Product.objects.filter(status=True, category__status=True)

    if category_id:
        products_qs = products_qs.filter(category_id=category_id)

    if sort == 'name_asc':
        products_qs = products_qs.order_by('name')
    elif sort == 'name_desc':
        products_qs = products_qs.order_by('-name')
    elif sort == 'price_low':
        products_qs = products_qs.order_by('selling_price')
    elif sort == 'price_high':
        products_qs = products_qs.order_by('-selling_price')
    else:
        products_qs = products_qs.order_by('-created_at')

    products_qs = products_qs.annotate(avg_rating=Avg('reviews__rating'))
    
    paginator = Paginator(products_qs, 12)  # 12 products per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = Category.objects.filter(status=True).annotate(product_count=Count('products'))[:4]

    context = {
        'lastcategory': categories,
        'productsreference': products_qs,
        'products': products_qs[:100],
        'categories': categories,
        'categories_blog': categories,
        'page_obj': page_obj,
        'products': page_obj.object_list,  # for loop
        'paginator': paginator,
        'current_page': page_obj.number,
        'is_paginated': page_obj.has_other_pages(),
        'page_title': 'Shop',
    }
    return render(request, 'frontend/pages/shop.html', context)

def shop_by_category(request, id):
    category = get_object_or_404(Category, id=id)

    # Filter products by category
    products_qs = Product.objects.filter(status=True, category__status=True, category_id=category.id)

    # Sorting
    sort = request.GET.get('sort')
    if sort == 'name_asc':
        products_qs = products_qs.order_by('name')
    elif sort == 'name_desc':
        products_qs = products_qs.order_by('-name')
    elif sort == 'price_low':
        products_qs = products_qs.order_by('selling_price')
    elif sort == 'price_high':
        products_qs = products_qs.order_by('-selling_price')
    else:
        products_qs = products_qs.order_by('-created_at')

    # Annotate rating
    products_qs = products_qs.annotate(avg_rating=Avg('reviews__rating'))

    # Pagination
    paginator = Paginator(products_qs, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Sidebar categories
    categories = Category.objects.filter(status=True).annotate(product_count=Count('products'))[:4]

    context = {
        'category': category,
        'products': page_obj.object_list,
        'page_obj': page_obj,
        'paginator': paginator,
        'current_page': page_obj.number,
        'is_paginated': page_obj.has_other_pages(),
        'categories': categories,
        'categories_blog': categories,
        'lastcategory': categories,
        'page_title': f'Category: {category.name}',
    }
    
    return render(request, 'frontend/pages/shop_by_category.html', context)

def detail(request, id):
    product_qs = Product.objects.filter(id=id).annotate(avg_rating=Avg('reviews__rating'))
    product = get_object_or_404(product_qs)

    sizes = ['Small', 'Medium', 'Large', 'Extra Large']
    featured_products = Product.objects.filter(status=True, category__status=True).annotate(avg_rating=Avg('reviews__rating'))[:6]
    context = {
        'product': product,
        'sizes': sizes,
        'featured_products': featured_products,
        'page_title': 'Detail',
        'stars': range(1, 6),
    }
    return render(request, 'frontend/pages/detail.html', context)
    
def add_to_cart(request, id):
    cart = request.session.get('cart', {})
    cart[str(id)] = cart.get(str(id), 0) + 1
    request.session['cart'] = cart
    return redirect('cart')

def cart(request):
    cart = request.session.get('cart', {})
    product_ids = cart.keys()
    products = Product.objects.filter(id__in=product_ids)

    cart_items = []
    total = 0

    for product in products:
        qty = cart[str(product.id)]
        subtotal = product.selling_price * qty
        total += subtotal
        cart_items.append({
            'product': product,
            'quantity': qty,
            'subtotal': subtotal
        })

    context = {
        'cart_items': cart_items,
        'total': total,
        'page_title': 'Your Cart',
    }
    return render(request, 'frontend/pages/cart.html', context)

def remove_from_cart(request, id):
    cart = request.session.get('cart', {})
    
    product_id = str(id)
    if product_id in cart:
        del cart[product_id]
        
    request.session['cart'] = cart
    return redirect('cart')

@csrf_exempt
def update_cart(request):
    if request.method == 'POST':
        cart = request.session.get('cart', {})
        for key, value in request.POST.items():
            if key.startswith('qty_'):
                product_id = key.replace('qty_', '')
                try:
                    qty = int(value)
                    if qty > 0:
                        cart[product_id] = qty
                    else:
                        cart.pop(product_id, None)
                except ValueError:
                    continue
        request.session['cart'] = cart
    return redirect('cart')

@login_required(login_url='login_user')
@csrf_exempt
def checkout(request):
    cart = request.session.get('cart', {})
    if not cart:
        messages.warning(request, "Your cart is empty.")
        return redirect('cart')

    product_ids = [int(pid) for pid in cart.keys()]
    products = Product.objects.filter(id__in=product_ids)

    cart_items = []
    total = 0
    for product in products:
        qty = cart[str(product.id)]
        subtotal = product.selling_price * qty
        total += subtotal
        cart_items.append({
            'product': product,
            'quantity': qty,
            'subtotal': subtotal
        })

    if request.method == 'POST':
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')
        country = request.POST.get('billing_country', '')
        state = request.POST.get('billing_state', '')
        postal_code = request.POST.get('billing_postal_code', '')
        note = request.POST.get('billing_note', '')

        order = Order.objects.create(
            user=request.user,
            first_name=first_name,
            last_name=last_name,
            email=email,
            phone=phone,
            address=address,
            country=country,
            state=state,
            postal_code=postal_code,
            total_amount=total,
            note=note,
        )

        for item in cart_items:
            OrderItem.objects.create(
                order=order,
                product=item['product'],
                quantity=item['quantity'],
                price=item['product'].selling_price
            )

        if request.POST.get('ship_to_diff') == '1':
            ShippingInfo.objects.create(
                order=order,
                full_name=request.POST.get('shipping_fname', '') + " " + request.POST.get('shipping_lname', ''),
                email=request.POST.get('shipping_email'),
                phone=request.POST.get('shipping_phone'),
                address=request.POST.get('shipping_address'),
                country=request.POST.get('shipping_country', ''),
                postal_code=request.POST.get('shipping_postal_code', '')
            )
        else:
            ShippingInfo.objects.create(
                order=order,
                full_name=first_name + " " + last_name,
                email=email,
                phone=phone,
                address=address,
                country=country,
                postal_code=postal_code
            )

        payment_method_id = request.POST.get('payment_method')
        qr_image = request.FILES.get('qr_image')
        is_paid = bool(qr_image)

        try:
            method = PaymentMethod.objects.get(id=payment_method_id)
        except PaymentMethod.DoesNotExist:
            messages.error(request, "Invalid payment method.")
            return redirect('checkout')

        Payment.objects.create(
            order=order,
            payment_method=method,
            qr_image=qr_image,
            paid=is_paid
        )

        if is_paid:
            # order.is_paid = True
            order.save()
        
        Notification.objects.create(
            user=request.user,
            title="Order Confirmed",
            message=f"Your order #{order.id} has been placed successfully!",
            link=f"/order/detail/{order.id}/"
        )

        request.session['cart'] = {}

        return redirect('thankyou')
    payment_methods = PaymentMethod.objects.all()

    context = {
        'cart_items': cart_items,
        'total': total,
        'page_title': 'Checkout',
        'payment_methods' : payment_methods,
    }
    return render(request, 'frontend/pages/checkout.html', context)

def thankyou(request):
    
    context = {
        
        'page_title' : 'Thank You',
    }
    return render(request, 'frontend/pages/thankyou.html', context)

@login_required(login_url='login_user')
def user_order_history(request):
    orders = Order.objects.filter(user=request.user).order_by('-created_at')
    return render(request, 'frontend/pages/order_history.html', {
        'orders': orders,
        'page_title': 'Orders History'
    })
    
def user_order_detail(request, order_id):
    order = get_object_or_404(Order, id=order_id, user=request.user)

    # ✅ Use 'items' as related_name
    items = order.items.all()

    return render(request, 'frontend/pages/order_detail.html', {
        'order': order,
        'items': items,
        'today': timezone.now(),
         'page_title': 'Order Detail'

    })

def catalogue(request):
    category_id = request.GET.get('category')
    
    # Sorting
    sort = request.GET.get('sort')
    products_qs = Product.objects.filter(status=True, category__status=True)

    if category_id:
        products_qs = products_qs.filter(category_id=category_id)

    if sort == 'name_asc':
        products_qs = products_qs.order_by('name')
    elif sort == 'name_desc':
        products_qs = products_qs.order_by('-name')
    elif sort == 'price_low':
        products_qs = products_qs.order_by('selling_price')
    elif sort == 'price_high':
        products_qs = products_qs.order_by('-selling_price')
    else:
        products_qs = products_qs.order_by('-created_at')

    products_qs = products_qs.annotate(avg_rating=Avg('reviews__rating'))
    
    # Pagination
    paginator = Paginator(products_qs, 12)  # 12 products per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Categories
    categories = Category.objects.filter(status=True).annotate(product_count=Count('products'))[:4]

    context = {
        'lastcategory': categories,
        'productsreference': products_qs,
        'products': products_qs[:100],
        'categories': categories,
        'categories_blog': categories,
        'page_obj': page_obj,
        'products': page_obj.object_list,  # for loop
        'paginator': paginator,
        'current_page': page_obj.number,
        'is_paginated': page_obj.has_other_pages(),
        'page_title': 'Catalogue',
    }
    
    return render(request, 'frontend/pages/catalogue.html', context)

def newarrival(request):
    category_id = request.GET.get('category')
    
    # Sorting
    sort = request.GET.get('sort')

    one_week_ago = timezone.now() - timedelta(days=7)
    products_qs = Product.objects.filter(created_at__gte=one_week_ago, status=True).order_by('-created_at')

    if category_id:
        products_qs = products_qs.filter(category_id=category_id)

    if sort == 'name_asc':
        products_qs = products_qs.order_by('name')
    elif sort == 'name_desc':
        products_qs = products_qs.order_by('-name')
    elif sort == 'price_low':
        products_qs = products_qs.order_by('selling_price')
    elif sort == 'price_high':
        products_qs = products_qs.order_by('-selling_price')
    else:
        products_qs = products_qs.order_by('-created_at')

    products_qs = products_qs.annotate(avg_rating=Avg('reviews__rating'))
    
     # Pagination
    paginator = Paginator(products_qs, 12)  # 12 products per page
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Categories
    categories = Category.objects.filter(status=True).annotate(product_count=Count('products'))[:4]

    context = {
        'lastcategory': categories,
        'productsreference': products_qs,
        'products': products_qs[:100],
        'categories': categories,
        'categories_blog': categories,
        'page_obj': page_obj,
        'products': page_obj.object_list,  # for loop
        'paginator': paginator,
        'current_page': page_obj.number,
        'is_paginated': page_obj.has_other_pages(),
        'page_title': 'New Arrivals',
    }
    
    return render(request, 'frontend/pages/newarrivals.html', context)

def aboutus(request):
    features = Feature.objects.filter(status=True).order_by('-created_at')
    histories = History.objects.filter(status=True).order_by('-created_at')
    team_members = TeamMember.objects.filter(status=True).order_by('id')

    context = {
        'features': features,
        'histories': histories,
        'team_members': team_members,
        'page_title' : 'About Us'
    }
    return render(request, 'frontend/pages/about.html', context)

def contact(request):
    
    if request.method == "POST":
        fname = request.POST.get('c_fname')
        lname = request.POST.get('c_lname')
        email = request.POST.get('c_email')
        subject = request.POST.get('c_subject')
        message = request.POST.get('c_message')

        ContactMessage.objects.create(
            fname=fname,
            lname=lname,
            email=email,
            subject=subject,
            message=message
        )

        messages.success(request, "Your message has been sent successfully!")
        return redirect('contact') 
    
    branches = BranchLocation.objects.all()
    context = {
        'branches': branches,
        'page_title' : 'Contact',
    }
    
    return render(request, 'frontend/pages/contact.html', context)

@login_required(login_url='login_user')
def subscribe(request):
    if request.method == 'POST':
        form = SubscribeForm(request.POST)
        if form.is_valid():
            form.save()
        # redirect to previous page (even if invalid)
        return redirect(request.META.get('HTTP_REFERER', '/'))
    return redirect('/')
