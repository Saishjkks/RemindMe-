#from django.contrib import admin

# Register your models here.
from django.contrib import admin
from .models import Reminder

admin.site.register(Reminder)