from django.urls import path
from . import views

urlpatterns = [
   
    path('auth/signup', views.signup, name='signup'),
    path('auth/login', views.login, name='login'),

    path('admin/trains', views.add_train, name='add_train'),

   
    path('trains/search', views.search_trains, name='search_trains'),
    path('trains/<int:train_id>/availability', views.check_availability, name='check_availability'),

    
    path('bookings', views.create_booking, name='create_booking'),
]
