from django.urls import path

from . import views

urlpatterns = [
    path('', views.entry_list, name='entry_list'),
    path('<int:pk>/edit/', views.entry_edit, name='entry_edit'),
    path('<int:pk>/toggle/', views.entry_toggle, name='entry_toggle'),
    path('<int:pk>/summarize/', views.entry_summarize, name='entry_summarize'),
    path('<int:pk>/delete/', views.entry_delete, name='entry_delete'),
]
