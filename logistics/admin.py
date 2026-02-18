from django.contrib import admin
from .models import Customer, Driver, PickupRequest, Upload

# Register your models here.
admin.site.register(Customer)
admin.site.register(Driver)
admin.site.register(PickupRequest)
admin.site.register(Upload)
