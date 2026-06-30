from django.urls import path
from . import views

app_name = 'leads'

urlpatterns = [
    path('', views.lead_list, name='list'),
    path('<int:pk>/', views.lead_detail, name='detail'),
    path('create/', views.lead_create, name='create'),
    path('<int:pk>/edit/', views.lead_update, name='update'),
    path('<int:pk>/delete/', views.lead_delete, name='delete'),
    path('<int:pk>/convert/', views.lead_convert, name='convert'),
]
