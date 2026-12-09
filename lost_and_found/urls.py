from django.urls import path
from . import views

app_name = 'lost_and_found'

urlpatterns = [
    path('', views.home, name='home'),                # главная
    path('listings/', views.listing_list, name='listing_list'),
    path('listings/<int:id>/', views.listing_detail, name='listing_detail'),
    path('statistics/', views.statistics, name='statistics'),
]