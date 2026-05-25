from django.urls import path
from . import views

urlpatterns = [
    # Публичные
    path('services/', views.ServiceListAPIView.as_view(), name='services'),

    # Клиент
    path('client/requests/', views.ServiceRequestCreateAPIView.as_view(), name='create_request'),

    # Менеджер
    path('manager/requests/', views.ServiceRequestListAPIView.as_view(), name='manager_requests'),
    path('manager/requests/<int:pk>/update/', views.ServiceRequestUpdateStatusAPIView.as_view(), name='update_status'),
    path('manager/cleaners/', views.CleanerListAPIView.as_view(), name='cleaner_list'),
    path('manager/assignments/', views.AssignmentCreateAPIView.as_view(), name='create_assignment'),

    # Уборщица
    path('cleaner/tasks/', views.CleanerTasksAPIView.as_view(), name='cleaner_tasks'),
]