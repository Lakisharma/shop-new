from decimal import Decimal
import json
import os
import razorpay
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from .models import registerdata, Category, Product, Cart, CartItem, Order

def get_razorpay_keys():
    env_path = os.path.join(settings.BASE_DIR, '.env')
    try:
        with open(env_path, 'r') as f:
            lines = f.readlines()
            for line in lines:
                if 'key_id,key_secret' in line:
                    parts = line.split(':')[1].strip()
                    keys = parts.split(',')
                    return keys[0], keys[1]
    except Exception:
        pass
    return 'rzp_test_HNgCYoQZ9HmHb2', 'eqUrCViiRPudXQhzNcrSh3T9'

# Try to import ReportLab for PDF generation
try:
    from reportlab.lib.pagesizes import letter
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch
    from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
    from reportlab.lib import colors
    HAS_REPORTLAB = True
except ImportError:
    HAS_REPORTLAB = False


def initialize_shop_data():
    if Category.objects.exists() or Product.objects.exists():
        return

    categories_data = [
        {
            'name': 'Electronics',
            'slug': 'electronics',
            'description': 'Latest devices and smart accessories.',
            'image_url': 'https://images.unsplash.com/photo-1517336714731-489689fd1ca8?auto=format&fit=crop&w=400&q=80',
        },
        {
            'name': 'Fashion',
            'slug': 'fashion',
            'description': 'Stylish outfits for every season.',
            'image_url': 'https://images.unsplash.com/photo-1522335789203-aabd1fc54bc9?auto=format&fit=crop&w=400&q=80',
        },
        {
            'name': 'Home',
            'slug': 'home',
            'description': 'Decor and kitchen essentials.',
            'image_url': 'https://images.unsplash.com/photo-1505693416388-ac5ce068fe85?auto=format&fit=crop&w=400&q=80',
        },
        {
            'name': 'Sports',
            'slug': 'sports',
            'description': 'Fitness gear and activewear.',
            'image_url': 'https://images.unsplash.com/photo-1556909218-31d62a9f8f30?auto=format&fit=crop&w=400&q=80',
        },
    ]

    created_categories = {}
    for category_data in categories_data:
        category, _ = Category.objects.get_or_create(
            slug=category_data['slug'],
            defaults={
                'name': category_data['name'],
                'description': category_data['description'],
                'image_url': category_data['image_url'],
            },
        )
        created_categories[category_data['slug']] = category

    products_data = [
        {
            'name': 'Noise-canceling Headphones',
            'description': 'Premium sound with 30-hour battery life.',
            'price': '129.00',
            'image_url': 'https://images.unsplash.com/photo-1510552776732-03e61cf4b144?auto=format&fit=crop&w=800&q=80',
            'is_featured': True,
            'is_new': True,
            'category': created_categories['electronics'],
        },
        {
            'name': 'Everyday Sneakers',
            'description': 'Comfortable style for daily wear.',
            'price': '89.00',
            'image_url': 'https://images.unsplash.com/photo-1523275335684-37898b6baf30?auto=format&fit=crop&w=800&q=80',
            'is_featured': True,
            'is_new': False,
            'category': created_categories['fashion'],
        },
        {
            'name': 'Smart Watch',
            'description': 'Track fitness, calls, and notifications.',
            'price': '159.00',
            'image_url': 'https://images.unsplash.com/photo-1483985988355-763728e1935b?auto=format&fit=crop&w=800&q=80',
            'is_featured': True,
            'is_new': True,
            'category': created_categories['electronics'],
        },
        {
            'name': 'Classic Denim Jacket',
            'description': 'Timeless style with a modern fit.',
            'price': '69.00',
            'image_url': 'https://images.unsplash.com/photo-1521334884684-d80222895322?auto=format&fit=crop&w=800&q=80',
            'is_featured': False,
            'is_new': True,
            'category': created_categories['fashion'],
        },
        {
            'name': 'Wooden Table Lamp',
            'description': 'Warm lighting for living spaces.',
            'price': '49.00',
            'image_url': 'https://images.unsplash.com/photo-1493666438817-866a91353ca9?auto=format&fit=crop&w=800&q=80',
            'is_featured': False,
            'is_new': False,
            'category': created_categories['home'],
        },
        {
            'name': 'Yoga Mat',
            'description': 'Comfortable, high-density exercise mat.',
            'price': '29.00',
            'image_url': 'https://images.unsplash.com/photo-1517832207067-4db24a2ae47c?auto=format&fit=crop&w=800&q=80',
            'is_featured': False,
            'is_new': False,
            'category': created_categories['sports'],
        },
    ]

    for product_data in products_data:
        Product.objects.get_or_create(
            name=product_data['name'],
            defaults={
                'description': product_data['description'],
                'price': product_data['price'],
                'image_url': product_data['image_url'],
                'is_featured': product_data['is_featured'],
                'is_new': product_data['is_new'],
                'category': product_data['category'],
            },
        )


def login(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        password = request.POST.get('password')
        if registerdata.objects.filter(name=name, password=password).exists():
            request.session['user_name'] = name
            return redirect('home')
        return render(request, 'register/login.html', {'error': 'Invalid ID or password'})

    return render(request, 'register/login.html')


def register(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        password = request.POST.get('password')

        registerdata.objects.create(name=name, email=email, password=password)
        return redirect('login')

    return render(request, 'register.html')


def home(request):
    if not request.session.get('user_name'):
        return redirect('login')

    initialize_shop_data()
    categories = Category.objects.all()
    featured_products = Product.objects.filter(is_featured=True)[:6]
    top_products = Product.objects.all()[:6]
    testimonials = [
        {
            'name': 'Riya Sharma',
            'quote': 'The shopping experience is smooth and fast. I received my order in just 2 days.',
            'tag': 'Verified buyer',
        },
        {
            'name': 'Aman Verma',
            'quote': 'Great products and excellent customer service. The site feels modern and easy to use.',
            'tag': 'Verified buyer',
        },
        {
            'name': 'Neha Gupta',
            'quote': 'The deals are amazing, and checkout was simple. I will shop again for sure.',
            'tag': 'Verified buyer',
        },
    ]

    return render(request, 'register/dashboard.html', {
        'user_name': request.session.get('user_name'),
        'categories': categories,
        'featured_products': featured_products,
        'top_products': top_products,
        'testimonials': testimonials,
    })


def logout(request):
    request.session.flush()
    return redirect('login')


def get_cart(request):
    session_id = request.session.session_key
    if not session_id:
        request.session.create()
        session_id = request.session.session_key

    cart, _ = Cart.objects.get_or_create(session_id=session_id)
    return cart


def cart_page(request):
    cart = get_cart(request)
    items = CartItem.objects.filter(cart=cart).select_related('product')
    total = sum(item.total_price() for item in items)

    return render(request, 'register/cart.html', {
        'items': items,
        'total': total,
    })


def add_to_cart(request):
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        product = get_object_or_404(Product, id=product_id)
        cart = get_cart(request)
        cart_item, created = CartItem.objects.get_or_create(
            cart=cart,
            product=product,
            defaults={'quantity': 1},
        )
        if not created:
            cart_item.quantity += 1
            cart_item.save()
        return redirect('cart')

    return redirect('home')


def update_cart(request):
    if request.method == 'POST':
        item_id = request.POST.get('item_id')
        action = request.POST.get('action')
        item = get_object_or_404(CartItem, id=item_id)

        if action == 'increase':
            item.quantity += 1
        elif action == 'decrease':
            item.quantity -= 1
            if item.quantity <= 0:
                item.delete()
                return JsonResponse({'removed': True})

        item.save()
        return JsonResponse({
            'quantity': item.quantity,
            'total_price': item.total_price(),
        })

    return JsonResponse({'error': 'Invalid request'}, status=400)

def checkout(request):
    cart = get_cart(request)
    items = CartItem.objects.filter(cart=cart).select_related('product')
    total = sum(item.total_price() for item in items)
    shipping = Decimal('50.00') if total > 0 else Decimal('0.00')
    grand_total = total + shipping
    success = None
    coupon_message = None
    discount = Decimal('0.00')
    form_data = {
        'name': '',
        'email': '',
        'phone': '',
        'address': '',
        'city': '',
        'pincode': '',
        'payment_method': 'card',
        'coupon_code': '',
    }

    coupon_definitions = {
        'SAVE10': {'type': 'percent', 'value': Decimal('0.10'), 'label': '10% off'},
        'DISC20': {'type': 'percent', 'value': Decimal('0.20'), 'label': '20% off'},
        'NEW30': {'type': 'percent', 'value': Decimal('0.30'), 'label': '30% off'},
        'VIP25': {'type': 'percent', 'value': Decimal('0.25'), 'label': '25% off'},
        'FLAT100': {'type': 'flat', 'value': Decimal('100.00'), 'label': '₹100 off'},
        'SAVE50': {'type': 'flat', 'value': Decimal('50.00'), 'label': '₹50 off'},
    }

    if request.method == 'POST':
        form_data = {
            'name': request.POST.get('name', ''),
            'email': request.POST.get('email', ''),
            'phone': request.POST.get('phone', ''),
            'address': request.POST.get('address', ''),
            'city': request.POST.get('city', ''),
            'pincode': request.POST.get('pincode', ''),
            'payment_method': request.POST.get('payment_method', 'card'),
            'coupon_code': request.POST.get('coupon_code', '').strip(),
        }

        coupon_code = form_data['coupon_code'].upper()
        if coupon_code in coupon_definitions:
            coupon = coupon_definitions[coupon_code]
            if coupon['type'] == 'percent':
                discount = (total * coupon['value']).quantize(Decimal('0.01'))
            else:
                discount = coupon['value']
            coupon_message = f"Coupon applied: {coupon['label']}"
        elif coupon_code:
            coupon_message = 'Invalid coupon code. No discount applied.'

        if discount > total:
            discount = total

        grand_total = total + shipping - discount
        if grand_total < Decimal('0.00'):
            grand_total = Decimal('0.00')

        if request.POST.get('place_order') and items.exists():
            order_items = [
                {
                    'name': item.product.name,
                    'quantity': item.quantity,
                    'price': str(item.product.price),
                    'total': str(item.total_price()),
                }
                for item in items
            ]

            order_data = {
                'items': order_items,
                'total': str(total),
                'shipping': str(shipping),
                'discount': str(discount),
                'grand_total': str(grand_total),
                'coupon_code': form_data['coupon_code'],
                'payment_method': form_data['payment_method'],
            }
            
            try:
                order = Order.objects.create(
                    user_name=form_data['name'],
                    email=form_data['email'],
                    phone=form_data['phone'],
                    address=form_data['address'],
                    city=form_data['city'],
                    pincode=form_data['pincode'],
                    payment_method=form_data['payment_method'],
                    coupon_code=form_data['coupon_code'],
                    items_json=json.dumps(order_items),
                    subtotal=total,
                    shipping=shipping,
                    discount=discount,
                    grand_total=grand_total,
                )
                request.session['last_order'] = order_data
                request.session['order_id'] = order.id
            except:
                request.session['last_order'] = order_data
                request.session['order_id'] = None
            
            if form_data['payment_method'] in ['card', 'upi']:
                return redirect('payment')
            else:
                CartItem.objects.filter(cart=cart).delete()
                if 'order' in locals():
                    order.status = 'completed'
                    order.save()
                return redirect('order_success')
        elif request.POST.get('place_order') and not items.exists():
            coupon_message = 'Your cart is empty. Add items before checking out.'

    grand_total = total + shipping - discount
    if grand_total < Decimal('0.00'):
        grand_total = Decimal('0.00')

    return render(request, 'register/checkout.html', {
        'items': items,
        'total': total,
        'shipping': shipping,
        'discount': discount,
        'grand_total': grand_total,
        'coupon_message': coupon_message,
        'form_data': form_data,
    })


def order_success(request):
    order_data = request.session.get('last_order')
    order_id = request.session.get('order_id')
    if not order_data:
        return redirect('home')

    return render(request, 'register/order_success.html', {
        'order': order_data,
        'order_id': order_id,
    })


def download_order_pdf(request, order_id):
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return redirect('home')

    # Prevent PDF download for cancelled orders
    if order.status == 'cancelled':
        return HttpResponse('Cannot download PDF for cancelled orders', status=403)

    if not HAS_REPORTLAB:
        return HttpResponse('PDF generation not available', status=400)

    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="order_{order_id}.pdf"'

    doc = SimpleDocTemplate(response, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        'CustomTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#0d4d99'),
        spaceAfter=30,
    )

    elements.append(Paragraph('Shop E-Commerce', title_style))
    elements.append(Paragraph(f'Order #{order.id}', styles['Heading2']))
    elements.append(Spacer(1, 12))

    info_data = [
        ['Name:', order.user_name],
        ['Email:', order.email],
        ['Phone:', order.phone],
        ['Address:', order.address],
        ['City:', order.city],
        ['Pincode:', order.pincode],
        ['Payment Method:', order.payment_method],
        ['Date:', order.created_at.strftime('%d-%m-%Y %H:%M')],
    ]

    info_table = Table(info_data, colWidths=[150, 300])
    info_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f5f7fb')),
        ('TEXTCOLOR', (0, 0), (-1, -1), colors.black),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, -1), 10),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 12),
        ('GRID', (0, 0), (-1, -1), 1, colors.grey),
    ]))
    elements.append(info_table)
    elements.append(Spacer(1, 20))

    elements.append(Paragraph('Order Items', styles['Heading2']))
    items = json.loads(order.items_json)
    item_data = [['Product', 'Quantity', 'Price', 'Total']]
    for item in items:
        item_data.append([item['name'], str(item['quantity']), f"₹{item['price']}", f"₹{item['total']}"])

    items_table = Table(item_data, colWidths=[200, 100, 100, 100])
    items_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0d4d99')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
    ]))
    elements.append(items_table)
    elements.append(Spacer(1, 20))

    totals_data = [
        ['Subtotal:', f"₹{order.subtotal}"],
        ['Shipping:', f"₹{order.shipping}"],
    ]
    if order.discount > 0:
        totals_data.append(['Discount:', f"-₹{order.discount}"])
    totals_data.append(['Grand Total:', f"₹{order.grand_total}"])

    totals_table = Table(totals_data, colWidths=[300, 150])
    totals_table.setStyle(TableStyle([
        ('ALIGN', (0, 0), (-1, -1), 'RIGHT'),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('FONTSIZE', (0, -1), (-1, -1), 12),
        ('TOPPADDING', (0, 0), (-1, -1), 8),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 8),
    ]))
    elements.append(totals_table)

    doc.build(elements)
    return response


def my_orders(request):
    if not request.session.get('user_name'):
        return redirect('login')

    user_name = request.session.get('user_name')
    orders = Order.objects.filter(user_name=user_name).order_by('-created_at')

    orders_list = []
    for order in orders:
        items = json.loads(order.items_json)
        orders_list.append({
            'id': order.id,
            'created_at': order.created_at,
            'items_count': len(items),
            'grand_total': order.grand_total,
            'status': 'Completed',
        })

    return render(request, 'register/my_orders.html', {
        'orders': orders_list,
        'user_name': user_name,
    })


def order_detail(request, order_id):
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return redirect('my_orders')

    # Prevent viewing details of cancelled orders
    if order.status == 'cancelled':
        return redirect('my_orders')

    items = json.loads(order.items_json)
    return render(request, 'register/order_detail.html', {
        'order': order,
        'items': items,
    })


def remove_item(request):
    if request.method == 'POST':
        item_id = request.POST.get('item_id')
        item = get_object_or_404(CartItem, id=item_id)
        item.delete()
        return JsonResponse({'success': True})

    return JsonResponse({'error': 'Invalid request'}, status=400)


def cancel_order(request, order_id):
    try:
        order = Order.objects.get(id=order_id)
    except Order.DoesNotExist:
        return redirect('my_orders')
    
    # Check if order belongs to logged-in user
    user_name = request.session.get('user_name')
    if order.user_name != user_name:
        return redirect('my_orders')
    
    # Only allow cancellation of pending orders
    if order.status == 'pending':
        order.status = 'cancelled'
        order.save()
    
    return redirect('order_detail', order_id=order_id)

def payment(request):
    order_id = request.session.get('order_id')
    if not order_id:
        return redirect('home')
    
    order = get_object_or_404(Order, id=order_id)
    
    key_id, key_secret = get_razorpay_keys()
    client = razorpay.Client(auth=(key_id, key_secret))
    
    amount = int(order.grand_total * 100)
    
    razorpay_order = client.order.create({
        "amount": amount,
        "currency": "INR",
        "payment_capture": "1"
    })
    
    context = {
        'order': order,
        'razorpay_order_id': razorpay_order['id'],
        'razorpay_merchant_key': key_id,
        'amount': amount,
        'currency': 'INR',
    }
    return render(request, 'register/payment.html', context)


def payment_success(request):
    if request.method == "POST":
        order_id = request.session.get('order_id')
        if not order_id:
            return redirect('home')
            
        order = get_object_or_404(Order, id=order_id)
        
        payment_id = request.POST.get('razorpay_payment_id', '')
        razorpay_order_id = request.POST.get('razorpay_order_id', '')
        signature = request.POST.get('razorpay_signature', '')
        
        key_id, key_secret = get_razorpay_keys()
        client = razorpay.Client(auth=(key_id, key_secret))
        
        params_dict = {
            'razorpay_order_id': razorpay_order_id,
            'razorpay_payment_id': payment_id,
            'razorpay_signature': signature
        }
        
        try:
            client.utility.verify_payment_signature(params_dict)
            order.status = 'completed'
            order.save()
            
            cart = get_cart(request)
            CartItem.objects.filter(cart=cart).delete()
            
            return redirect('order_success')
        except razorpay.errors.SignatureVerificationError:
            return HttpResponse("Payment Verification Failed")
            
    return redirect('home')
