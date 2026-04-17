from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('users/', include('apps.users.urls', namespace='users')),
    path('categories/', include('apps.categories.urls', namespace='categories')),
    path('comments/', include('apps.comments.urls', namespace='comments')),
    path('api/', include('apps.api.urls', namespace='api')),
    path('ckeditor/', include('ckeditor_uploader.urls')),
    # Articles is last — its catch-all <slug:slug>/ would swallow every other
    # prefix if it appeared earlier in the list.
    path('', include('apps.articles.urls', namespace='articles')),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
