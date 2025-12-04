from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import authenticate
from .models import CustomUser, Application, Review, Course
import re

class CustomUserCreationForm(UserCreationForm):
    full_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Иванов Иван Иванович'
        }),
        label='ФИО'
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'example@mail.ru'
        }),
        label='Email'
    )
    phone = forms.CharField(
        max_length=20,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': '8(999)123-45-67'
        }),
        label='Телефон'
    )
    
    class Meta:
        model = CustomUser
        fields = ['username', 'full_name', 'email', 'phone', 'password1', 'password2']
        widgets = {
            'username': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Логин (латиница и цифры, мин. 6 символов)'
            }),
        }
    
    def clean_username(self):
        username = self.cleaned_data['username']
        if len(username) < 6:
            raise forms.ValidationError('Логин должен содержать минимум 6 символов')
        if not re.match(r'^[a-zA-Z0-9]+$', username):
            raise forms.ValidationError('Логин должен содержать только латинские буквы и цифры')
        if CustomUser.objects.filter(username=username).exists():
            raise forms.ValidationError('Этот логин уже занят')
        return username
    
    def clean_full_name(self):
        full_name = self.cleaned_data['full_name']
        if not full_name.strip():
            raise forms.ValidationError('ФИО не может быть пустым')
        if not re.match(r'^[А-Яа-яЁё\s\-]+$', full_name):
            raise forms.ValidationError('ФИО должно содержать только кириллические символы, пробелы и дефисы')
        if len(full_name.split()) < 2:
            raise forms.ValidationError('Введите имя и фамилию (минимум два слова)')
        return full_name
    
    def clean_email(self):
        email = self.cleaned_data['email']
        if CustomUser.objects.filter(email=email).exists():
            raise forms.ValidationError('Этот email уже используется')
        return email
    
    def clean_phone(self):
        phone = self.cleaned_data['phone']
        if not re.match(r'^8\(\d{3}\)\d{3}-\d{2}-\d{2}$', phone):
            raise forms.ValidationError('Телефон должен быть в формате: 8(XXX)XXX-XX-XX')
        if CustomUser.objects.filter(phone=phone).exists():
            raise forms.ValidationError('Этот телефон уже используется')
        return phone
    
    def clean(self):
        cleaned_data = super().clean()
        password1 = cleaned_data.get('password1')
        password2 = cleaned_data.get('password2')
        
        if password1 and password2 and password1 != password2:
            raise forms.ValidationError('Пароли не совпадают')
        
        return cleaned_data

class LoginForm(forms.Form):
    username = forms.CharField(
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Введите логин'}),
        label='Логин'
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Введите пароль'}),
        label='Пароль'
    )
    
    def clean(self):
        cleaned_data = super().clean()
        username = cleaned_data.get('username')
        password = cleaned_data.get('password')
        
        if username and password:
            user = authenticate(username=username, password=password)
            if user is None:
                raise forms.ValidationError('Неверный логин или пароль')
        return cleaned_data


class ApplicationForm(forms.Form):
    course = forms.ChoiceField(
        choices=[],
        widget=forms.Select(attrs={'class': 'form-control', 'required': True}),
        label='Наименование курса*'
    )
    start_date = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
            'required': True
        }),
        label='Дата начала обучения*'
    )
    payment_method = forms.ChoiceField(
        choices=[
            ('cash', 'Наличными'),
            ('transfer', 'Перевод по номеру телефона'),
        ],
        widget=forms.Select(attrs={'class': 'form-control', 'required': True}),
        label='Способ оплаты*'
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        course_choices = [(c.id, c.get_name_display()) for c in Course.objects.all()]
        self.fields['course'].choices = [('', 'Выберите курс')] + course_choices

class ReviewForm(forms.ModelForm):
    class Meta:
        model = Review
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.Select(attrs={'class': 'form-control'}),
            'comment': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
        }