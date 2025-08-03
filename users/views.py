from django.shortcuts import render, redirect, HttpResponse
from django.contrib.auth.models import User, Group
from users.forms import CustomRegForm, LoginForm, AssignRoleForm, CreateGroupForm, CustomPasswordChangeForm, CustomPasswordResetForm, CustomPasswordResetConfirmForm, EditProfileForm
from django.contrib import messages
from django.contrib.auth.tokens import default_token_generator
from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Prefetch
from django.contrib.auth.views import LoginView
from django.views.generic import TemplateView
from django.contrib.auth.views import PasswordChangeView, PasswordResetView, PasswordResetConfirmView
from django.urls import reverse_lazy
from django.contrib.auth.models import User
from django.views.generic import UpdateView, CreateView, View
from django.contrib.auth import get_user_model
from django.utils.decorators import method_decorator

User = get_user_model()

"""User Role Checking"""

def is_admin(user):
    return user.groups.filter(name='Admin').exists()

'''Create your views here.'''

class SignUp(View):
    template_name = 'registration/register.html'

    def get(self, request, *args, **kwargs):
        form = CustomRegForm()
        return render(request, self.template_name, {'form':form})
    
    def post(self, request, *args, **kwargs):
        form = CustomRegForm(request.POST)

        if form.is_valid():
            user = form.save(commit=False)
            user.is_active = False
            user.set_password(form.cleaned_data.get('password1'))   # form theke user er deya pass: (User Model Object) er pass: field e hasing kore rakha hsse (user.set_password er maddome). Normaly korle (user.password) 
            user.save()
            messages.success(request, "A confirmation mail. please check your email")
            return redirect('sign-in')
        
        messages.error(request, 'Form is not valid!. Please try again...')
        return render(request, self.template_name, {'form':form})


class CustomLoginView(LoginView):
    form_class = LoginForm

    def get_success_url(self):
        next_url = self.request.GET.get('next') or self.request.POST.get('next')
        return next_url if next_url else super().get_success_url()


"""LogoutView urls.py te implement kra ase"""   


def activate_user(request, user_id, token):
    try:
        user = User.objects.get(id=user_id)
        if default_token_generator.check_token(user, token):
            user.is_active = True
            user.save()
            return redirect('sign-in')
        else:
            return HttpResponse('Invalid id or token')
    except User.DoesNotExist:
        return HttpResponse('user not found!!')
    

admin_dashboard_decorator = [login_required, user_passes_test(is_admin, login_url='no-permission')]
@method_decorator(admin_dashboard_decorator, name='dispatch')
class AdminDashboard(TemplateView):
    template_name = 'admin/dashboard.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        users = User.objects.prefetch_related(Prefetch('groups', queryset=Group.objects.all(), to_attr='all_groups'))

        for user in users:
            if user.all_groups:
                user.group_name = user.all_groups[0].name
            else:
                user.group_name = "No groups assign"

        context['users'] = users
        return context
    


@method_decorator(user_passes_test(is_admin, login_url='no-permission'), name='dispatch')
class AssignRole(View):
    template_name = 'admin/assign_role.html'

    def get(self, request, user_id, *args, **kwargs):
        user = User.objects.get(id=user_id)
        form = AssignRoleForm()
        return render(request, self.template_name, {'form':form})
    
    def post(self, request, user_id, *args, **kwargs):
        user = User.objects.get(id=user_id)
        form = AssignRoleForm(request.POST)

        if form.is_valid():
            role = form.cleaned_data.get('role')
            user.groups.clear()
            user.groups.add(role)
            messages.success(request, f"{user.username} has been assign to the {role} role.")
            return redirect('admin-dashboard')
        
        messages.error(request, "Form is not valid!. Please try again...")
        return render(request, self.template_name, {'form':form})
    


create_group_decorator = [login_required, user_passes_test(is_admin, login_url='no-permission')]
@method_decorator(create_group_decorator, name='dispatch')
class CreateGroup(CreateView):
    model = Group
    form_class = CreateGroupForm
    template_name = 'admin/create_group.html'

    def post(self, request, *args, **kwargs):
        group_form = self.get_form()

        if group_form.is_valid():
            group_form.save()
            messages.success(request, 'Successfully Created New Group')
            return redirect(reverse_lazy('create-group'))



group_list_decorator = [login_required, user_passes_test(is_admin, login_url='no-permission')]
@method_decorator(group_list_decorator, name='dispatch')
class GroupList(TemplateView):
    template_name = 'admin/group_list.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['groups'] = Group.objects.prefetch_related('permissions')

        return context


class ProfileView(TemplateView):
    template_name = 'accounts/profile.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        user = self.request.user

        context['username'] = user.username
        context['email'] = user.email
        context['name'] = user.get_full_name()
        context['bio'] = user.bio
        context['profile_image'] = user.profile_image

        context['member_since'] = user.date_joined
        context['last_login'] = user.last_login
        return context
    

class CustomPasswordChangeView(PasswordChangeView):
    template_name = 'accounts/password_change.html'
    form_class = CustomPasswordChangeForm



class CustomPasswordResetView(PasswordResetView):
    template_name = 'accounts/password_reset.html'
    form_class = CustomPasswordResetForm
    email_template_name = 'accounts/reset_email.html'
    success_url = reverse_lazy('sign-in')

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['protocol'] = 'https' if self.request.is_secure() else 'http'
        context['domain'] = self.request.get_host()
        return context

    def form_valid(self, form):
        messages.success(self.request, 'A Reset email sent. Please check your email.')
        return super().form_valid(form)
    

class CustomPasswordResetConfirmView(PasswordResetConfirmView):
    template_name = 'accounts/password_reset.html'
    form_class = CustomPasswordResetConfirmForm
    success_url = reverse_lazy('sign-in')

    def form_valid(self, form):
        messages.success(self.request, 'Password Reset Successfully.')
        return super().form_valid(form)
    


class EditProfileView(UpdateView):
    model = User
    form_class = EditProfileForm
    template_name = 'accounts/update_profile.html'
    context_object_name = 'form'

    def get_object(self):
        return self.request.user

    def form_valid(self, form):
        form.save()
        return redirect('profile')