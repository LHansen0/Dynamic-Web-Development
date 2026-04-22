from django.urls import path
from . import views

app_name = 'store'

urlpatterns = [
    path('', views.game_list, name='game_list'),
    path('hardware/', views.hardware_list, name='hardware_list'),
    path('deals/', views.deals, name='deals'),
    path('newsletter/', views.newsletter_signup, name='newsletter_signup'),
    path('<slug:slug>/', views.product_detail, name='product_detail'),
]
