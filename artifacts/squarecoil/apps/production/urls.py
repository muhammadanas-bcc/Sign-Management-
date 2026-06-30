from django.urls import path
from . import views

app_name = 'production'

urlpatterns = [
    path('', views.production_list, name='list'),
    path('<int:pk>/', views.production_detail, name='detail'),
    path('create/<int:job_pk>/', views.production_create, name='create'),
    path('<int:pk>/update-stage/', views.update_stage, name='update_stage'),
    path('<int:pk>/upload-photo/', views.upload_photo, name='upload_photo'),
    path('<int:pk>/report-issue/', views.report_issue, name='report_issue'),
]
