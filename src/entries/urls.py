from django.urls import path

from . import views

urlpatterns = [
    path('', views.entry_list, name='entry_list'),
    path('quick-add/', views.entry_quick_add, name='entry_quick_add'),
    path('clear-done/', views.entry_clear_done, name='entry_clear_done'),
    path('bulk/', views.entry_bulk, name='entry_bulk'),
    path('<int:pk>/edit/', views.entry_edit, name='entry_edit'),
    path('<int:pk>/toggle/', views.entry_toggle, name='entry_toggle'),
    path('<int:pk>/summarize/', views.entry_summarize, name='entry_summarize'),
    path('<int:pk>/delete/', views.entry_delete, name='entry_delete'),
    path('<int:pk>/subtasks/', views.subtask_add, name='subtask_add'),
    path('subtasks/<int:pk>/toggle/', views.subtask_toggle, name='subtask_toggle'),
    path('subtasks/<int:pk>/delete/', views.subtask_delete, name='subtask_delete'),
]
