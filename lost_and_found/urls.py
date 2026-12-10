from django.urls import path
from . import views

app_name = 'lost_and_found'

urlpatterns = [
    path('', views.home, name='home'),
    path('profile/', views.profile, name='profile'),
    path('listings/', views.listing_list, name='listing_list'),
    path('listings/<int:listing_id>/favorite/', views.toggle_favorite, name='toggle_favorite'),
    path('listings/<int:id>/', views.listing_detail, name='listing_detail'),
    path('statistics/', views.statistics, name='statistics'),
]