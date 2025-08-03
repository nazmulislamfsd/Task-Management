from django.urls import path
from tasks.views import dashboard, UserDashboard, ManagerDashboard, DeleteTask, CreateProject, CreateTask, UpdateTask, ViewTask, TaskDetails

urlpatterns = [
    path('user-dashboard/', UserDashboard.as_view(), name='user-dashboard'),
    path('manager-dashboard/',ManagerDashboard.as_view(), name='manager-dashboard'),
    path('create-task/', CreateTask.as_view(), name='create-task'),
    path('view-task/', ViewTask.as_view(), name='view-task'),
    path('task/<int:task_id>/details', TaskDetails.as_view(), name='task-details'),
    path('update-task/<int:id>/', UpdateTask.as_view(), name='update-task'),
    path('delete-task/<int:id>/', DeleteTask.as_view(), name='delete-task'),
    path('dashboard/', dashboard, name='dashboard'),
    path('create-project/', CreateProject.as_view(), name='create-project'),
]