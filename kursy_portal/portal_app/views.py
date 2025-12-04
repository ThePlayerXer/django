from django.shortcuts import render, redirect
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import CustomUserCreationForm, LoginForm, ApplicationForm
from .models import Application, Course

def home_view(request):
    return render(request, 'home.html')

def register_view(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            try:
                user = form.save()
                login(request, user)
                messages.success(request, 'Регистрация прошла успешно!')
                return redirect('home')
            except Exception as e:
                messages.error(request, f'Ошибка при регистрации: {str(e)}')
        else:
            # Форма не валидна - ошибки уже в form.errors
            messages.error(request, 'Пожалуйста, исправьте ошибки в форме')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'registration/register.html', {'form': form})

def login_view(request):
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                messages.success(request, f'Добро пожаловать, {username}!')
                
                # Если это администратор
                if username == 'Admin':
                    return redirect('/admin/')
                return redirect('home')
            else:
                messages.error(request, 'Неверный логин или пароль')
    else:
        form = LoginForm()
    
    return render(request, 'registration/login.html', {'form': form})

def logout_view(request):
    logout(request)
    messages.info(request, 'Вы успешно вышли из системы.')
    return redirect('home')

def auto_login_test(request):
    """Автоматический вход для тестирования"""
    user = authenticate(username='testuser', password='testpass123')
    if user:
        login(request, user)
        messages.success(request, f'Вы вошли как тестовый пользователь: {user.username}')
    else:
        # Создаем тестового пользователя если его нет
        from .models import CustomUser
        try:
            custom_user = CustomUser.objects.create_user(
                username='testuser',
                password='testpass123',
                full_name='Тестовый Пользователь',
                email='test@example.com',
                phone='8(999)123-45-67'
            )
            login(request, custom_user)
            messages.success(request, 'Создан и выполнен вход как тестовый пользователь')
        except Exception as e:
            messages.error(request, f'Ошибка: {e}')
    
    return redirect('home')

@login_required
def applications_list_view(request):
    applications = Application.objects.filter(user=request.user)
    return render(request, 'applications/list.html', {'applications': applications})

@login_required
def create_application_view(request):
    if not request.user.is_authenticated:
        messages.error(request, 'Для создания заявки необходимо войти в систему')
        return redirect('login')
    
    if request.method == 'POST':
        form = ApplicationForm(request.POST)
        if form.is_valid():
            try:
                course_id = form.cleaned_data['course']
                start_date = form.cleaned_data['start_date']
                payment_method = form.cleaned_data['payment_method']
                
                course = Course.objects.get(id=course_id)
                application = Application.objects.create(
                    user=request.user,
                    course=course,
                    start_date=start_date,
                    payment_method=payment_method,
                    status='new'
                )
                messages.success(request, f'Заявка #{application.id} успешно создана!')
                return redirect('applications_list')
                
            except Course.DoesNotExist:
                messages.error(request, 'Выбранный курс не найден')
            except Exception as e:
                messages.error(request, f'Ошибка при создании заявки: {str(e)}')
    else:
        form = ApplicationForm()
    
    return render(request, 'applications/create.html', {'form': form})