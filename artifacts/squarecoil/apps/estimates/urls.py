from django.urls import path
from . import views

app_name = 'estimates'

urlpatterns = [
    path('', views.estimate_list, name='list'),
    path('<int:pk>/', views.estimate_detail, name='detail'),
    path('create/', views.estimate_create, name='create'),
    path('<int:pk>/edit/', views.estimate_update, name='update'),
    path('<int:pk>/approve/', views.estimate_approve, name='approve'),
    path('<int:pk>/to-job/', views.estimate_to_job, name='to_job'),
]
