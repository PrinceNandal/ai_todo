from django.urls import path

from . import views

urlpatterns = [
    path('', views.entry_list, name='entry_list'),
    path('<int:pk>/delete/', views.entry_delete, name='entry_delete'),
]
