from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static
from .views.user_view import create_user, fetch_users, fetch_user, update_user, delete_users
from .views.authentication_view import login, refresh_token, logout, reset_password, activate_users
from .views.to_do_view import create_to_do, fetch_to_dos, fetch_to_do, update_to_do, delete_to_dos
from .views.experiment_view import fetch_experiments, create_experiment, fetch_categories

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('core.urls')),
    # Users
    path('api/to-do-list-django/v1/user/create', create_user),
    path('api/to-do-list-django/v1/user/fetch', fetch_users),
    path('api/to-do-list-django/v1/user/fetch-by-id/<int:id>', fetch_user),
    path('api/to-do-list-django/v1/user/update/<int:id>', update_user),
    path('api/to-do-list-django/v1/user/delete', delete_users),
    # Authentication
    path('api/to-do-list-django/v1/authentication/login', login),
    path('api/to-do-list-django/v1/authentication/refresh-token', refresh_token),
    path('api/to-do-list-django/v1/authentication/logout', logout),
    path('api/to-do-list-django/v1/authentication/reset-password', reset_password),
    path('api/to-do-list-django/v1/authentication/activate-users', activate_users),
    path('api/to-do-list-django/v1/authentication/activate-users', activate_users),
    # To Dos
    path('api/to-do-list-django/v1/to-do/create', create_to_do),
    path('api/to-do-list-django/v1/to-do/fetch', fetch_to_dos),
    path('api/to-do-list-django/v1/to-do/fetch-by-id/<int:id>', fetch_to_do),
    path('api/to-do-list-django/v1/to-do/update/<int:id>', update_to_do),
    path('api/to-do-list-django/v1/to-do/delete', delete_to_dos),
    # Experiments
    path('api/to-do-list-django/v1/experiment/fetch', fetch_experiments),
    path('api/to-do-list-django/v1/experiment/create', create_experiment),
    path('api/to-do-list-django/v1/experiment/fetch-category', fetch_categories),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)