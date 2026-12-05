from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='index'),
    path('api/click/', views.click, name='click'),
    path('api/buy/<int:upgrade_id>/', views.buy_upgrade, name='buy_upgrade'),
    path('api/tick/', views.passive_tick, name='passive_tick'),
    path('api/reset/', views.reset_game, name='reset_game'),
]