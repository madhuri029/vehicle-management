from django.contrib import admin

# Register your models here.

from .models import Shipment, Driver

admin.site.register(Shipment)
admin.site.register(Driver)