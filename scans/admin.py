from django.contrib import admin
from . models import Animal

# Register your models here.

class ScanAdmin(admin.ModelAdmin):
    list_display = ['tag_no', 'status', 'last_seen']
    

admin.site.register(Animal, ScanAdmin)
