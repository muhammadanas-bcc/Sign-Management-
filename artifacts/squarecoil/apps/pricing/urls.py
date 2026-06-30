from django.urls import path
from . import views

app_name = 'pricing'

urlpatterns = [
    path('', views.pricing_dashboard, name='dashboard'),
    path('sign-types/', views.sign_type_list, name='sign_type_list'),
    path('sign-types/create/', views.sign_type_create, name='sign_type_create'),
    path('sign-types/<int:pk>/edit/', views.sign_type_update, name='sign_type_update'),
    path('rules/', views.pricing_rule_list, name='rule_list'),
    path('rules/create/', views.pricing_rule_create, name='rule_create'),
    path('rules/<int:pk>/edit/', views.pricing_rule_update, name='rule_update'),
    path('api/get-pricing/', views.get_sign_pricing, name='get_pricing'),
]
