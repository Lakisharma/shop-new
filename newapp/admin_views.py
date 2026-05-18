from django.shortcuts import render, redirect, get_object_or_404
from django.http import HttpResponseForbidden
from .models import registerdata, Category, Product, Order, login, Cart

MODELS_MAP = {
    'users': registerdata,
    'categories': Category,
    'products': Product,
    'orders': Order,
}

def admin_dashboard(request):
    """Custom admin dashboard showing all data from Django models"""
    
    stats = {
        'users': registerdata.objects.count(),
        'categories': Category.objects.count(),
        'products': Product.objects.count(),
        'orders': Order.objects.count(),
    }
    
    all_data = {
        'users': registerdata.objects.all().order_by('-id')[:10],
        'products': Product.objects.all().order_by('-id')[:10],
        'orders': Order.objects.all().order_by('-created_at')[:10],
    }
    
    context = {
        'stats': stats,
        'all_data': all_data,
        'total_products': stats['products'],
        'total_users': stats['users'],
    }
    
    return render(request, 'admin_dashboard.html', context)


def admin_table_view(request, table_name):
    """View all records of a specific table"""
    if table_name not in MODELS_MAP:
        return HttpResponseForbidden("Invalid table name.")
    
    model = MODELS_MAP[table_name]
    if table_name == 'orders':
        records = model.objects.all().order_by('-created_at')
    else:
        records = model.objects.all().order_by('-id')
    
    context = {
        'table_name': table_name,
        'table_name_display': table_name.title(),
        'records': records,
        'record_count': records.count(),
    }
    
    return render(request, 'admin_table_view.html', context)


def admin_add_record(request, table_name):
    if table_name not in MODELS_MAP:
        return HttpResponseForbidden("Invalid table name.")
    
    model = MODELS_MAP[table_name]
    
    if request.method == "POST":
        if table_name == 'users':
            name = request.POST.get("name")
            email = request.POST.get("email")
            password = request.POST.get("password")
            model.objects.create(name=name, email=email, password=password)
            
        elif table_name == 'categories':
            name = request.POST.get("name")
            slug = request.POST.get("slug")
            description = request.POST.get("description")
            image_url = request.POST.get("image_url")
            model.objects.create(name=name, slug=slug, description=description, image_url=image_url)
            
        elif table_name == 'products':
            category_id = request.POST.get("category")
            category = get_object_or_404(Category, id=category_id)
            name = request.POST.get("name")
            description = request.POST.get("description")
            price = request.POST.get("price")
            image_url = request.POST.get("image_url")
            is_featured = request.POST.get("is_featured") == "on"
            is_new = request.POST.get("is_new") == "on"
            model.objects.create(
                category=category, name=name, description=description, 
                price=price, image_url=image_url, is_featured=is_featured, is_new=is_new
            )
            
        # Don't usually add orders from admin panel in this simple setup
        
        return redirect('admin_table_view', table_name=table_name)
        
    table_name_display = table_name.title()
    categories = Category.objects.all() if table_name == 'products' else None
    
    return render(request, 'admin_form.html', {
        'table_name': table_name, 
        'table_name_display': table_name_display,
        'categories': categories
    })


def admin_edit_record(request, table_name, record_id):
    if table_name not in MODELS_MAP:
        return HttpResponseForbidden("Invalid table name.")
        
    model = MODELS_MAP[table_name]
    record = get_object_or_404(model, id=record_id)
    
    if request.method == "POST":
        if table_name == 'users':
            record.name = request.POST.get("name")
            record.email = request.POST.get("email")
            password = request.POST.get("password")
            if password:
                record.password = password
            record.save()
            
        elif table_name == 'categories':
            record.name = request.POST.get("name")
            record.slug = request.POST.get("slug")
            record.description = request.POST.get("description")
            record.image_url = request.POST.get("image_url")
            record.save()
            
        elif table_name == 'products':
            category_id = request.POST.get("category")
            record.category = get_object_or_404(Category, id=category_id)
            record.name = request.POST.get("name")
            record.description = request.POST.get("description")
            record.price = request.POST.get("price")
            record.image_url = request.POST.get("image_url")
            record.is_featured = request.POST.get("is_featured") == "on"
            record.is_new = request.POST.get("is_new") == "on"
            record.save()
            
        elif table_name == 'orders':
            record.status = request.POST.get("status")
            record.save()
            
        return redirect('admin_table_view', table_name=table_name)
        
    table_name_display = table_name.title()
    categories = Category.objects.all() if table_name == 'products' else None
    
    return render(request, 'admin_form.html', {
        'table_name': table_name, 
        'table_name_display': table_name_display,
        'record': record,
        'categories': categories
    })


def admin_delete_record(request, table_name, record_id):
    if table_name not in MODELS_MAP:
        return HttpResponseForbidden("Invalid table name.")
        
    model = MODELS_MAP[table_name]
    record = get_object_or_404(model, id=record_id)
    record.delete()
    return redirect('admin_table_view', table_name=table_name)
