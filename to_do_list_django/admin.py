from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, ToDo, Experiment, ExperimentImage

class CustomUserAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'is_superuser', 'is_staff', 'is_active', 'date_joined')

class ToDoAdmin(admin.ModelAdmin):
    list_display = ('custom_user', 'title', 'description', 'is_completed', 'due_date', 'created_at', 'updated_at')

class ExperimentAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'created_at', 'updated_at')

class ExperimentImageAdmin(admin.ModelAdmin):
    list_display = ('experiment', 'image', 'name', 'created_at', 'updated_at')

admin.site.register(CustomUser, CustomUserAdmin)
admin.site.register(ToDo, ToDoAdmin)
admin.site.register(Experiment, ExperimentAdmin)
admin.site.register(ExperimentImage, ExperimentImageAdmin)