from django.db import models
from django.contrib.auth.models import AbstractUser
from rest_framework_simplejwt.tokens import RefreshToken

class User(AbstractUser):
    ROLE_CHOICES = [
        ('client', 'Клиент'),
        ('manager', 'Менеджер'),
        ('cleaner', 'Уборщица'),
    ]
    role = models.CharField('Роль', max_length=20, choices=ROLE_CHOICES, default='client')
    phone = models.CharField('Телефон', max_length=20, unique=True)
    full_name = models.CharField('Полное имя', max_length=150)

    class Meta:
        verbose_name = 'Пользователь'
        verbose_name_plural = 'Пользователи'

    def __str__(self):
        return f"{self.full_name} ({self.role})"

    def get_tokens(self):
        """Генерация JWT-токенов для пользователя"""
        refresh = RefreshToken.for_user(self)
        return {
            'refresh': str(refresh),
            'access': str(refresh.access_token),
        }


class Service(models.Model):
    """Модель услуги (вид клининговых работ)"""
    name = models.CharField('Название услуги', max_length=255)
    price = models.DecimalField('Цена', max_digits=10, decimal_places=2)
    description = models.TextField('Описание', blank=True)

    class Meta:
        verbose_name = 'Услуга'
        verbose_name_plural = 'Услуги'

    def __str__(self):
        return f"{self.name} — {self.price} руб."


class ServiceRequest(models.Model):
    """Модель заявки на уборку"""
    STATUS_CHOICES = [
        ('new', 'Новая'),
        ('confirmed', 'Подтверждена'),
        ('assigned', 'Назначена уборщица'),
        ('in_progress', 'В работе'),
        ('completed', 'Выполнена'),
        ('cancelled', 'Отменена'),
    ]

    client = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'client'}, verbose_name='Клиент')
    service = models.ForeignKey(Service, on_delete=models.CASCADE, verbose_name='Услуга')
    address = models.TextField('Адрес уборки')
    preferred_date = models.DateField('Желаемая дата')
    status = models.CharField('Статус', max_length=20, choices=STATUS_CHOICES, default='new')
    comment = models.TextField('Комментарий', blank=True)
    created_at = models.DateTimeField('Дата создания', auto_now_add=True)

    class Meta:
        verbose_name = 'Заявка'
        verbose_name_plural = 'Заявки'

    def __str__(self):
        return f"Заявка №{self.id} — {self.client.full_name}"


class Assignment(models.Model):
    """Модель назначения уборщицы на заявку"""
    request = models.OneToOneField(ServiceRequest, on_delete=models.CASCADE, verbose_name='Заявка')
    cleaner = models.ForeignKey(User, on_delete=models.CASCADE, limit_choices_to={'role': 'cleaner'}, verbose_name='Уборщица')
    assigned_at = models.DateTimeField('Дата назначения', auto_now_add=True)
    completed_at = models.DateTimeField('Дата завершения', null=True, blank=True)

    class Meta:
        verbose_name = 'Назначение'
        verbose_name_plural = 'Назначения'

    def __str__(self):
        return f"Назначение: заявка №{self.request.id} → {self.cleaner.full_name}"