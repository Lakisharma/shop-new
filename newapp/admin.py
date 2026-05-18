from django.contrib import admin
from .models import registerdata, login, Category, Product, Cart, CartItem

# Register your models here.
admin.site.register(registerdata)
admin.site.register(login)
admin.site.register(Category)
admin.site.register(Product)
admin.site.register(Cart)
admin.site.register(CartItem)

