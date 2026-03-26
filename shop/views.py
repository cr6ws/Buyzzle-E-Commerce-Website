# filepath: shop/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout as auth_logout
from django.contrib.auth.models import User
from django.contrib.auth.decorators import login_required, user_passes_test
from .models import Product, Order, UserProfile, Cart, Review
from .forms import UserRegistrationForm, UserLoginForm, ProductForm, UserUpdateForm, ReviewForm
from django.core.mail import send_mail, EmailMessage
from django.template.loader import render_to_string
from django.utils.html import strip_tags
from django.http import JsonResponse, HttpResponseRedirect
from django.db import transaction
from django.core.serializers import serialize
from django.contrib.auth.forms import AuthenticationForm
from django.db.models import Sum
from django.urls import reverse
from .decorators import staff_member_required_custom
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib.auth.views import LoginView
from .forms import AdminLoginForm
from django.contrib.auth import logout
from django.shortcuts import redirect
from django.views import View
from decimal import Decimal, InvalidOperation
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse

def home(request):
    products = Product.objects.all()
    return render(request, 'shop/home.html', {'products': products})

def register(request):
    if request.method == 'POST':
        form = UserRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            user.set_password(form.cleaned_data['password'])
            user.save()
            UserProfile.objects.create(
                user=user, 
                first_name=user.first_name, 
                last_name=user.last_name, 
                email=user.email
            )
            return redirect('login')
    else:
        form = UserRegistrationForm()
    return render(request, 'shop/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = UserLoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('home')
    else:
        form = UserLoginForm()
    return render(request, 'shop/login.html', {'form': form})

def logout_view(request):
    auth_logout(request)
    return redirect('home')

def product_detail(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    reviews = product.reviews.all()
    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.product = product
            review.user = request.user
            review.save()
            return redirect('product_detail', product_id=product.id)
    else:
        form = ReviewForm()
    return render(request, 'shop/product_detail.html', {'product': product, 'reviews': reviews, 'form': form})

@login_required
def place_order_form(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    return render(request, 'shop/place_order_form.html', {'product': product})

@login_required(login_url='login')
@transaction.atomic
def place_order(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        name = request.POST['name']
        email = request.POST['email']
        address = request.POST['address']
        contact_number = request.POST['contact_number']
        quantity = int(request.POST['quantity'])
        
        # Check if there is enough stock available
        if product.stock < quantity:
            return render(request, 'shop/place_order_form.html', {
                'product': product,
                'error': 'Not enough stock available.'
            })
        
        try:
            total = Decimal(product.price * quantity).quantize(Decimal('0.01'))
        except InvalidOperation:
            return render(request, 'shop/place_order_form.html', {
                'product': product,
                'error': 'Invalid price format.'
            })
        
        with transaction.atomic():
            order = Order.objects.create(
                user=request.user,
                product=product,
                quantity=quantity,
                total=total,
                address=address,
                contact_number=contact_number
            )
            # Decrease stock
            product.stock -= quantity
            product.save()
        
        # Send order confirmation email
        subject = 'Leo-Ecommerce Order Confirmation'
        html_message = render_to_string('shop/order_email_item.html', {
            'order': order,
            'name': name,
            'address': address
        })
        plain_message = strip_tags(html_message)
        from_email = 'johnchristianleoncio4@gmail.com'
        send_mail(subject, plain_message, from_email, [email], html_message=html_message)
        
        return redirect('order_success')
    
    return render(request, 'shop/place_order_form.html', {'product': product})

@login_required
@transaction.atomic
def place_order_all(request):
    cart_items = Cart.objects.filter(user=request.user)
    if request.method == 'POST':
        name = request.POST['name']
        email = request.POST['email']
        address = request.POST['address']
        contact_number = request.POST['contact_number']
        total = sum(item.product.price * item.quantity for item in cart_items)
        order_items = []
        for item in cart_items:
            # Check stock for each item
            if item.product.stock < item.quantity:
                return render(request, 'shop/place_order_all.html', {
                    'cart_items': cart_items,
                    'error': f"Not enough stock available for {item.product.name}."
                })
            order = Order.objects.create(
                user=request.user,
                product=item.product,
                quantity=item.quantity,
                total=item.product.price * item.quantity,
                address=address,
                contact_number=contact_number
            )
            # Decrease stock for the product
            item.product.stock -= item.quantity
            item.product.save()
            order_items.append(order)
        cart_items.delete()
        # Send order confirmation email
        subject = 'Leo-Ecommerce Order Confirmation'
        html_message = render_to_string('shop/order_email.html', {
            'cart_items': order_items,
            'total': total,
            'name': name,
            'address': address
        })
        plain_message = strip_tags(html_message)
        from_email = 'johnchristianleoncio4@gmail.com'
        send_mail(subject, plain_message, from_email, [email], html_message=html_message)
        return redirect('order_success')
    return render(request, 'shop/place_order_all.html', {'cart_items': cart_items})

@login_required(login_url='login')
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart_item, created = Cart.objects.get_or_create(
        user=request.user,
        product=product,
        defaults={'quantity': 1}
    )
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    return JsonResponse({'success': True, 'message': f'{product.name} has been added to your cart.'})

@login_required
def cart(request):
    cart_items = Cart.objects.filter(user=request.user)
    return render(request, 'shop/cart.html', {'cart_items': cart_items})

@login_required
def remove_from_cart(request, cart_id):
    cart_item = get_object_or_404(Cart, id=cart_id, user=request.user)
    cart_item.delete()
    return redirect('cart')

@login_required
def edit_cart(request, cart_id):
    cart_item = get_object_or_404(Cart, id=cart_id, user=request.user)
    if request.method == 'POST':
        quantity = int(request.POST['quantity'])
        cart_item.quantity = quantity
        cart_item.save()
        return redirect('cart')
    return render(request, 'shop/edit_cart.html', {'cart_item': cart_item})

@login_required
def order_history(request):
    orders = Order.objects.filter(user=request.user)
    return render(request, 'shop/order_history.html', {'orders': orders})

@staff_member_required_custom
def admin_dashboard(request):
    recent_orders = Order.objects.order_by('-order_date')[:5]
    top_selling_products = Product.objects.annotate(total_sold=Sum('order__quantity')).order_by('-total_sold')[:5]
    low_stock_alerts = Product.objects.filter(stock__lte=10).order_by('stock')[:5]
    context = {
        'recent_orders': recent_orders,
        'top_selling_products': top_selling_products,
        'low_stock_alerts': low_stock_alerts,
    }
    return render(request, 'shop/admin_dashboard.html', context)

@staff_member_required_custom
def admin_products(request):
    qs = Product.objects.all()
    products_json = list(qs.values('id','name','brand','category','price','stock','image'))
    return render(request, 'shop/admin_products.html', {
        'products': qs,
        'products_json': products_json
    })

@staff_member_required_custom
def admin_orders(request):
    orders = Order.objects.all()
    return render(request, 'shop/admin_orders.html', {'orders': orders})

@staff_member_required
def admin_users(request):
    users = User.objects.all()
    return render(request, 'shop/admin_users.html', {
        'users': users,
    })

@staff_member_required_custom
def add_product(request):
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('admin_products')
    else:
        form = ProductForm()
    return render(request, 'shop/add_product.html', {'form': form})

@staff_member_required_custom
def edit_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        form = ProductForm(request.POST, request.FILES, instance=product)
        if form.is_valid():
            form.save()
            return redirect('admin_products')
    else:
        form = ProductForm(instance=product)
    return render(request, 'shop/edit_product.html', {'form': form})

@staff_member_required_custom
def delete_product(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    if request.method == 'POST':
        product.delete()
        return redirect('admin_products')
    return render(request, 'shop/delete_product.html', {'product': product})

@staff_member_required_custom
def delete_order(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    order.delete()
    return HttpResponseRedirect(reverse('admin_orders'))

@staff_member_required
def delete_user(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        user.delete()
        return redirect('admin_users')
    return redirect('admin_users')

def order_success(request):
    return render(request, 'shop/order_success.html')

def search_products(request):
    products = Product.objects.all()
    product_list = []
    for product in products:
        product_list.append({
            'id': product.id,
            'name': product.name,
            'brand': product.brand,
            'description': product.description,
            'price': product.price,
            'category': product.category,
            'stock': product.stock,
            'image': product.image.url if product.image else ''
        })
    return JsonResponse(product_list, safe=False)

@login_required
def profile(request):
    return render(request, 'shop/profile.html', {'user': request.user})

class AdminLoginView(LoginView):
    template_name = 'shop/admin_login.html'
    authentication_form = AdminLoginForm

    def get_success_url(self):
        return reverse('admin_dashboard')

def admin_logout(request):
    logout(request)
    return redirect('admin_login')

class AdminLogoutView(View):
    def post(self, request):
        logout(request)
        return redirect('admin_login')
    
@login_required
def delete_review(request, review_id):
    review = get_object_or_404(Review, id=review_id, user=request.user)
    product_id = review.product.id
    review.delete()
    return redirect('product_detail', product_id=product_id)

def about(request):
    return render(request, 'shop/about.html')

def contact(request):
    return render(request, 'shop/contact.html')

def terms(request):
    return render(request, 'shop/terms.html')

@staff_member_required_custom
@csrf_exempt
def update_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if request.method == 'POST':
        status = request.POST.get('status')
        if status in dict(Order.STATUS_CHOICES):
            order.status = status
            order.save()
    return redirect('admin_orders')

@staff_member_required
def update_order_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    if request.method == 'POST':
        status = request.POST.get('status')
        if status in dict(Order.STATUS_CHOICES):
            order.status = status
            order.save()

            # Send email notification to the user
            subject = f"Order #{order.id} Status Update"
            message = f"Dear {order.user.username},\n\nYour order status has been updated to: {status}.\n\nThank you for shopping with us!"
            email = EmailMessage(subject, message, to=[order.user.email])
            email.send()

    return redirect('admin_orders')

@login_required
def user_order_tracking(request):
    orders = Order.objects.filter(user=request.user).order_by('-order_date')
    return render(request, 'shop/user_order_tracking.html', {'orders': orders})