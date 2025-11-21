"""
URL configuration for smartdiary project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/4.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
# smartdiary/urls.py
from django.contrib import admin
from django.urls import path, include
from django.views.generic import RedirectView
from .views import home

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', home, name='home'),
    path('', RedirectView.as_view(pattern_name='notes:list', permanent=False)),  # home redirects to notes list
    path('notes/', include('notes.urls', namespace='notes')),
    path('employees/', include('employees.urls')),
    path('attendance/', include('attendance.urls', namespace='attendance')),
    path('loans/', include('loans.urls', namespace='loans')),



]
