from django.contrib import admin
from django.urls import path
from django.contrib.auth import views as auth_views
from reminders import views

urlpatterns = [

    path('admin/', admin.site.urls),

    # Authentication
    path(
        'login/',
        auth_views.LoginView.as_view(
            template_name='registration/login.html'
        ),
        name='login'
    ),

    path(
        'logout/',
        auth_views.LogoutView.as_view(),
        name='logout'
    ),

    
    # Dashboard
    path('', views.dashboard, name='dashboard'),

    # Reminder actions
    path(
        'delete/<int:reminder_id>/',
        views.delete_reminder,
        name='delete_reminder'
    ),

    path(
        'toggle/<int:reminder_id>/',
        views.toggle_reminder,
        name='toggle_reminder'
    ),

    path(
        'edit/<int:reminder_id>/',
        views.edit_reminder,
        name='edit_reminder'
    ),

    # Email history
    path(
        'email-history/',
        views.email_history,
        name='email_history'
    ),

]