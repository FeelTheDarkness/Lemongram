"""
URL configuration for myproject project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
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

from django.contrib import admin
from django.urls import path, include
from core import views as core_views
from django.conf import settings
from django.conf.urls.static import static
from django.contrib.auth import views as auth_views
from core.forms import LoginForm

urlpatterns = [
    path("admin/", admin.site.urls),
    path('accounts/edit/', core_views.edit_profile, name='edit_profile'),
    path('accounts/signup/', core_views.signup, name='signup'),
    path('accounts/login/', auth_views.LoginView.as_view(template_name='registration/login.html', authentication_form=LoginForm), name='login'),
    path('accounts/', include('django.contrib.auth.urls')),
    path('post/new/', core_views.create_post, name='create_post'),
    path('profile/<str:username>/', core_views.profile, name='profile'),
    path('follow/', core_views.follow_user, name='follow_user'),
    path('like/', core_views.like_post, name='like_post'),
    path('post/<int:post_id>/', core_views.post_detail, name='post_detail'),
    path('', core_views.feed, name='feed'),  # Add a home page that shows the feed
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)