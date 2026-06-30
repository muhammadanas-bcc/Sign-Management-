from django.urls import path
from . import views

app_name = 'installation'

urlpatterns = [
    path('', views.installation_list, name='list'),
    path('<int:pk>/', views.installation_detail, name='detail'),
    path('create/', views.installation_create, name='create'),
    path('<int:pk>/edit/', views.installation_update, name='update'),
    path('<int:pk>/upload-photo/', views.upload_photo, name='upload_photo'),
]
