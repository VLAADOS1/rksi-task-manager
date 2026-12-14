from django.contrib import admin
from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path
from django.views.generic import TemplateView
from tasks import views
from users.views import register

urlpatterns = [
    path("", TemplateView.as_view(template_name="home.html"), name="home"),
    path("admin/", admin.site.urls),
    path("tasks/", views.task_list, name="task-list"),
    path("tasks/new/", views.task_form, name="task-new"),
    path("tasks/<int:task_id>/edit/", views.task_form, name="task-edit"),
    path("tasks/<int:task_id>/delete/", views.task_delete, name="task-delete"),
    path("tasks/<int:task_id>/toggle/", views.task_toggle, name="task-toggle"),
    path("users/register/", register, name="register"),
    path("users/login/", LoginView.as_view(template_name="auth_form.html", extra_context={"heading":"Вход"}, redirect_authenticated_user=True), name="login"),
    path("users/logout/", LogoutView.as_view(), name="logout"),
]
