from django.urls import path
from . import views

urlpatterns = [
    path('', views.home_view, name='home'),
    path('register/', views.register_view, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('auto-login/', views.auto_login_test, name='auto_login'),
    path('applications/', views.applications_list_view, name='applications_list'),
    path('applications/create/', views.create_application_view, name='create_application'),
]