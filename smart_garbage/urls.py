"""
URL configuration for smart_garbage project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path
from myapp.views import (
    index, about, contact, login_view, register_view, logout_view, admin_dashboard,
    admin_agencies_list, admin_agency_detail, admin_approve_agency, admin_reject_agency, admin_assign_areas,
    admin_areas_list, admin_add_area, admin_delete_area,
    admin_users_list, admin_toggle_user_status, admin_pickups_list, admin_complaints_list, admin_resolve_complaint, 
    admin_payments_list, admin_performance, admin_workers_list,
    # Agency views
    agency_dashboard, agency_areas, agency_workers, agency_add_worker, agency_edit_worker,
    agency_delete_worker, agency_pickups, agency_pickup_detail, agency_update_pickup, agency_schedule, agency_analytics, agency_payments,
    # User views
    user_dashboard, user_request_pickup, user_my_requests, user_pay_pickup, mark_notification_read, user_analytics, user_profile,
    # Feedback
    user_submit_feedback, agency_feedback_list, admin_feedback_list, user_reviews
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', index, name='index'),
    path('about/', about, name='about'),
    path('contact/', contact, name='contact'),
    path('login/', login_view, name='login'),
    path('register/', register_view, name='register'),
    path('logout/', logout_view, name='logout'),
    
    # Admin Dashboard
    path('custom-admin/dashboard/', admin_dashboard, name='admin_dashboard'),
    
    # Agency Management (Admin)
    path('custom-admin/agencies/', admin_agencies_list, name='admin_agencies_list'),
    path('custom-admin/agencies/<int:agency_id>/', admin_agency_detail, name='admin_agency_detail'),
    path('custom-admin/agencies/<int:agency_id>/approve/', admin_approve_agency, name='admin_approve_agency'),
    path('custom-admin/agencies/<int:agency_id>/reject/', admin_reject_agency, name='admin_reject_agency'),
    path('custom-admin/agencies/<int:agency_id>/assign-areas/', admin_assign_areas, name='admin_assign_areas'),
    
    # Area Management (Admin)
    path('custom-admin/areas/', admin_areas_list, name='admin_areas_list'),
    path('custom-admin/areas/add/', admin_add_area, name='admin_add_area'),
    path('custom-admin/areas/<int:area_id>/delete/', admin_delete_area, name='admin_delete_area'),
    
    # User Management (Admin)
    path('custom-admin/users/', admin_users_list, name='admin_users_list'),
    path('custom-admin/users/<int:user_id>/toggle-status/', admin_toggle_user_status, name='admin_toggle_user_status'),
    
    # Pickup Management (Admin)
    path('custom-admin/pickups/', admin_pickups_list, name='admin_pickups_list'),
    
    # Complaint Management (Admin)
    path('custom-admin/complaints/', admin_complaints_list, name='admin_complaints_list'),
    path('custom-admin/complaints/<int:complaint_id>/resolve/', admin_resolve_complaint, name='admin_resolve_complaint'),
    
    # Reports & Analytics (Admin)
    path('custom-admin/payments/', admin_payments_list, name='admin_payments_list'),
    path('custom-admin/performance/', admin_performance, name='admin_performance'),
    
    # Extended Management (Admin)
    path('custom-admin/workers/', admin_workers_list, name='admin_workers_list'),
    
    # Agency Dashboard
    path('agency/dashboard/', agency_dashboard, name='agency_dashboard'),
    path('agency/areas/', agency_areas, name='agency_areas'),
    
    # Agency Workers
    path('agency/workers/', agency_workers, name='agency_workers'),
    path('agency/workers/add/', agency_add_worker, name='agency_add_worker'),
    path('agency/workers/<int:worker_id>/edit/', agency_edit_worker, name='agency_edit_worker'),
    path('agency/workers/<int:worker_id>/delete/', agency_delete_worker, name='agency_delete_worker'),
    
    # Agency Pickups
    path('agency/pickups/', agency_pickups, name='agency_pickups'),
    path('agency/pickups/<int:pickup_id>/', agency_pickup_detail, name='agency_pickup_detail'),
    path('agency/pickups/<int:pickup_id>/update/', agency_update_pickup, name='agency_update_pickup'),
    
    # Agency Schedule
    path('agency/schedule/', agency_schedule, name='agency_schedule'),
    path('agency/analytics/', agency_analytics, name='agency_analytics'),
    path('agency/payments/', agency_payments, name='agency_payments'),
    
    # User Panel
    path('user/dashboard/', user_dashboard, name='user_dashboard'),
    path('user/request-pickup/', user_request_pickup, name='user_request_pickup'),
    path('user/my-requests/', user_my_requests, name='user_my_requests'),
    path('user/requests/<int:pickup_id>/pay/', user_pay_pickup, name='user_pay_pickup'),
    path('user/notifications/<int:notification_id>/read/', mark_notification_read, name='mark_notification_read'),
    path('user/requests/<int:pickup_id>/feedback/', user_submit_feedback, name='user_submit_feedback'),
    path('user/reviews/', user_reviews, name='user_reviews'),
    path('user/analytics/', user_analytics, name='user_analytics'),
    path('user/profile/', user_profile, name='user_profile'),
    
    # Feedback (Agency/Admin)
    path('agency/feedback/', agency_feedback_list, name='agency_feedback_list'),
    path('custom-admin/feedback/', admin_feedback_list, name='admin_feedback_list'),
]


