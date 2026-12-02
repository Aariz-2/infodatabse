from django.urls import path # type: ignore
from . import views


urlpatterns = [
    path("", views.home, name="home"),
    path("create-account/", views.create_account, name="create_account"),
    path("user-login/", views.user_login, name="user_login"),
    path("admin-login/", views.admin_login, name="admin_login"),
    path("user-portal/", views.user_portal, name="user_portal"),
    path("admin-portal/", views.admin_portal, name="admin_portal"),
    path("toggle-hash/", views.toggle_hash, name="toggle_hash"),
    path("logout/", views.logout_view, name="logout"),
    path("approve-profile/<int:req_id>/", views.approve_profile_request, name="approve_profile_request"),
    path("reject-profile/<int:req_id>/", views.reject_profile_request, name="reject_profile_request"),
]
