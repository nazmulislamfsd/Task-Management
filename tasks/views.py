from django.shortcuts import render, redirect
from django.http import HttpResponse
from tasks.forms import TaskModelForm, TaskDetailsModelform, ProjectModelForm
from tasks.models import Task, Task_detail, Project
from django.db.models import Q, Count
from django.contrib import messages
from django.contrib.auth.decorators import login_required, user_passes_test, permission_required
from users.views import is_admin
from django.views import View
from django.utils.decorators import method_decorator
from django.views.generic.base import ContextMixin
from django.views.generic import TemplateView, DeleteView, CreateView, DetailView, UpdateView
from django.urls import reverse_lazy

'''User Role Checking'''

def is_manager(user):
    return user.groups.filter(name='Manager').exists()

def is_user(user):
    return user.groups.filter(name='User').exists()


'''Create your views here.'''

@method_decorator(user_passes_test(is_user, login_url='no-permission'), name='dispatch')
class UserDashboard(TemplateView):
    template_name = 'dashboard/employee_dashboard.html'


@method_decorator(user_passes_test(is_manager, login_url='no-permission'), name='dispatch')
class ManagerDashboard(TemplateView):
    template_name = 'dashboard/manager_dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        counts = Task.objects.aggregate(
            total = Count('id'),
            completed = Count('id', filter=Q(status="COMPLETED")),
            in_progress = Count('id', filter=Q(status="IN_PROGRESS")),
            pending = Count('id', filter=Q(status="PENDING"))
        )

        base_query = Task.objects.select_related('details').prefetch_related('assigned_to')
        type = self.request.GET.get('type','all')

        if type=='complete':
            tasks = base_query.filter(status="COMPLETED")
        elif type == 'in_progress':
            tasks = base_query.filter(status="IN_PROGRESS")
        elif type == 'pending':
            tasks = base_query.filter(status="PENDING")
        elif type == 'all':
            tasks = base_query.all()

        context['tasks'] = tasks
        context['counts'] = counts

        return context


create_decorators = [login_required, permission_required("tasks.add_task", login_url='no-permission')]
@method_decorator(create_decorators, name="dispatch")
class CreateTask(ContextMixin, View):
    """For Creating Task"""

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['task_form'] = TaskModelForm
        context['task_details_form'] = TaskDetailsModelform

        return context

    template_name = "taskForm.html"

    def get(self, request, *args, **kwargs):
        context = self.get_context_data()
        return render(request, self.template_name, context)

    def post(self, request, *args, **kwargs):
        task_form = TaskModelForm(request.POST)
        task_details_form = TaskDetailsModelform(request.POST, request.FILES)

        if task_form.is_valid() and task_details_form.is_valid():
            '''For Model Form Data'''
            task = task_form.save()
            task_detail = task_details_form.save(commit=False)
            task_detail.task = task
            task_detail.save()

            messages.success(request, "Successfully Created Task")
            return redirect("create-task")



update_decorator = [login_required, permission_required("tasks.change_task", login_url='no-permission')]
@method_decorator(update_decorator, name='dispatch')
class UpdateTask(UpdateView):
    model = Task
    form_class = TaskModelForm
    template_name = 'taskForm.html'
    context_object_name = 'task'
    pk_url_kwarg = 'id'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['task_form'] = self.get_form()
        print(context)
        if hasattr(self.object, 'details') and self.object.details:
            context['task_details_form'] = TaskDetailsModelform(instance=self.object.details)
        else:
            context['task_details_form'] = TaskDetailsModelform()
        return context
    
    def post(self, request, *args, **kwargs):
        self.object = self.get_object()
        task_form = TaskModelForm(request.POST, instance=self.object)
        task_details_form = TaskDetailsModelform(request.POST, request.FILES, instance=getattr(self.object, 'details', None))

        if task_form.is_valid() and task_details_form.is_valid():
            '''For django Model Form'''

            task = task_form.save()
            task_detail = task_details_form.save(commit=False)
            task_detail.task = task
            task_detail.save()

            messages.success(request, "Task Update Successfully")
            return redirect("update-task", self.object.id)
        
        return redirect("update-task", self.object.id)



delete_decorator =[login_required, permission_required('tasks.delete_task', login_url='no-permission')]
@method_decorator(delete_decorator, name='dispatch')
class DeleteTask(DeleteView):

    def post(self, request, id, *args, **kwargs):
        task = Task.objects.get(id=id)
        task.delete()

        messages.success(request, 'Successfully Deleted Task')
        return redirect(reverse_lazy('manager-dashboard'))
    
    def get(self, request, *args, **kwargs):

        messages.error(request, 'Something went wrong!!! Please try again')
        return redirect(reverse_lazy('manager-dashboard'))



view_task_decorator = [login_required, permission_required('tasks.view_task', login_url='no-permission')]
@method_decorator(view_task_decorator, name='dispatch')
class ViewTask(TemplateView):
    template_name = 'view_task.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['tasks'] = Task.objects.select_related("details").all()

        return context



task_details_decorator = [login_required, permission_required('tasks.view_task_detail', login_url='no-permission')]
@method_decorator(task_details_decorator, name='dispatch')
class TaskDetails(DetailView):
    model = Task
    context_object_name = 'task'
    template_name = 'task_details.html'
    pk_url_kwarg = 'task_id'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['status_choices'] = Task.STATUS_CHOICES
        
        return context
    
    def post(self, request, *args, **kwargs):
        task = self.get_object()

        select_status = request.POST.get('task_status')
        task.status = select_status
        task.save()
        
        return redirect('task-details', task.id)
    


@login_required
def dashboard(request):
    if is_user(request.user):
        return redirect('user-dashboard')
    elif is_manager(request.user):
        return redirect('manager-dashboard')
    elif is_admin(request.user):
        return redirect('admin-dashboard')
    

create_project_decorator = [login_required, permission_required('tasks.add_project', login_url='no-permission')]
@method_decorator(create_project_decorator, name='dispatch')
class CreateProject(CreateView):
    model = Project
    form_class = ProjectModelForm
    template_name = 'create_project.html'

    def post(self, request, *args, **kwargs):
        messages.success(request, 'Successfully Created New Project')
        return redirect(reverse_lazy('create-project'))


