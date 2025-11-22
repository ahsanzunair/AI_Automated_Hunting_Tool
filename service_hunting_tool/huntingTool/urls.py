from django.urls import path
from .import views

urlpatterns = [
    path('', views.search_services, name='home'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.logout_view, name='logout'),
    path('search_services/', views.search_services, name='search_services'),
    path('insights_view/', views.insights_view, name='insights_view'),
    path('visualize_data/', views.visualize_data, name='visualize_data'),
    path('sales_pie_chart/', views.sales_pie_chart, name='sales_pie_chart')
]
