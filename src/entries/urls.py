from django.urls import path

from . import views

urlpatterns = [
    path('', views.entry_list, name='entry_list'),
    path('quick-add/', views.entry_quick_add, name='entry_quick_add'),
    path('plan/', views.entry_plan, name='entry_plan'),
    path('review/', views.entry_review, name='entry_review'),
    path('plan/clear/', views.entry_plan_clear, name='entry_plan_clear'),
    path('backup/', views.backup_page, name='backup'),
    path('backup/download/', views.backup_download, name='backup_download'),
    path('backup/import/', views.backup_import, name='backup_import'),
    path('clear-done/', views.entry_clear_done, name='entry_clear_done'),
    path('bulk/', views.entry_bulk, name='entry_bulk'),
    path('<int:pk>/edit/', views.entry_edit, name='entry_edit'),
    path('<int:pk>/snooze/', views.entry_snooze, name='entry_snooze'),
    path('<int:pk>/toggle/', views.entry_toggle, name='entry_toggle'),
    path('<int:pk>/pin/', views.entry_pin, name='entry_pin'),
    path('<int:pk>/summarize/', views.entry_summarize, name='entry_summarize'),
    path('<int:pk>/delete/', views.entry_delete, name='entry_delete'),
    path('<int:pk>/subtasks/', views.subtask_add, name='subtask_add'),
    path('<int:pk>/suggest-steps/', views.entry_suggest_steps, name='entry_suggest_steps'),
    path('<int:pk>/duplicate/', views.entry_duplicate, name='entry_duplicate'),
    path('<int:pk>/improve-title/', views.entry_improve_title, name='entry_improve_title'),
    path('<int:pk>/find-todos/', views.entry_find_todos, name='entry_find_todos'),
    path('<int:pk>/add-todos/', views.entry_add_todos, name='entry_add_todos'),
    path('subtasks/<int:pk>/toggle/', views.subtask_toggle, name='subtask_toggle'),
    path('subtasks/<int:pk>/delete/', views.subtask_delete, name='subtask_delete'),
]
