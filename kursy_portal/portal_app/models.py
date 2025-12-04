from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator

class CustomUser(AbstractUser):
    phone_regex = RegexValidator(
        regex=r'^8\(\d{3}\)\d{3}-\d{2}-\d{2}$',
        message="Телефон должен быть в формате: 8(XXX)XXX-XX-XX"
    )
    
    phone = models.CharField(
        max_length=20,
        validators=[phone_regex],
        verbose_name='Телефон'
    )
    full_name = models.CharField(
        max_length=100,
        verbose_name='ФИО'
    )
    email = models.EmailField(unique=True)
    
    # Добавляем related_name для устранения конфликта
    groups = models.ManyToManyField(
        'auth.Group',
        related_name='customuser_set',
        blank=True,
        help_text='The groups this user belongs to.',
        verbose_name='groups'
    )
    user_permissions = models.ManyToManyField(
        'auth.Permission',
        related_name='customuser_set',
        blank=True,
        help_text='Specific permissions for this user.',
        verbose_name='user permissions'
    )
    
    def __str__(self):
        return self.username

class Course(models.Model):
    COURSE_CHOICES = [
        ('algorithms', 'Основы алгоритмизации и программирования'),
        ('web_design', 'Основы веб-дизайна'),
        ('databases', 'Основы проектирования баз данных'),
    ]
    
    name = models.CharField(max_length=100, choices=COURSE_CHOICES, verbose_name='Название курса')
    
    def __str__(self):
        return self.get_name_display()

class Application(models.Model):
    STATUS_CHOICES = [
        ('new', 'Новая'),
        ('in_progress', 'Идет обучение'),
        ('completed', 'Обучение завершено'),
    ]
    
    PAYMENT_CHOICES = [
        ('cash', 'Наличными'),
        ('transfer', 'Перевод по номеру телефона'),
    ]
    
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, verbose_name='Пользователь')
    course = models.ForeignKey(Course, on_delete=models.CASCADE, verbose_name='Курс')
    start_date = models.DateField(verbose_name='Дата начала обучения')
    payment_method = models.CharField(max_length=20, choices=PAYMENT_CHOICES, verbose_name='Способ оплаты')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new', verbose_name='Статус')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата создания')
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f'Заявка #{self.id} - {self.user.username}'

class Review(models.Model):
    application = models.OneToOneField(Application, on_delete=models.CASCADE, verbose_name='Заявка')
    rating = models.IntegerField(choices=[(i, i) for i in range(1, 6)], verbose_name='Оценка')
    comment = models.TextField(verbose_name='Комментарий')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата отзыва')
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f'Отзыв на заявку #{self.application.id}'