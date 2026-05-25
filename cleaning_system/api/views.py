from rest_framework import generics, status, permissions
from rest_framework.response import Response
from .models import Service, ServiceRequest, User, Assignment
from .serializers import ServiceSerializer, ServiceRequestSerializer, UserSerializer, AssignmentSerializer


# ========== ПУБЛИЧНЫЕ (доступны всем) ==========
class ServiceListAPIView(generics.ListAPIView):
    """Список услуг (доступен всем)"""
    permission_classes = [permissions.AllowAny]
    queryset = Service.objects.all()
    serializer_class = ServiceSerializer


# ========== КЛИЕНТ ==========
class ServiceRequestCreateAPIView(generics.CreateAPIView):
    """Создание заявки (только авторизованный клиент)"""
    permission_classes = [permissions.IsAuthenticated]
    queryset = ServiceRequest.objects.all()
    serializer_class = ServiceRequestSerializer

    def perform_create(self, serializer):
        if self.request.user.role != 'client':
            raise PermissionError('Только клиенты могут создавать заявки')
        serializer.save(client=self.request.user)


# ========== МЕНЕДЖЕР ==========
class ServiceRequestListAPIView(generics.ListAPIView):
    """Список всех заявок (только менеджер)"""
    permission_classes = [permissions.IsAuthenticated]
    queryset = ServiceRequest.objects.all()
    serializer_class = ServiceRequestSerializer

    def get_queryset(self):
        # Только менеджер может видеть список всех заявок
        if self.request.user.role != 'manager':
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("У вас нет прав для просмотра заявок")
        return super().get_queryset()

class ServiceRequestUpdateStatusAPIView(generics.UpdateAPIView):
    """Обновление статуса заявки (менеджер или уборщица)"""
    permission_classes = [permissions.IsAuthenticated]
    queryset = ServiceRequest.objects.all()
    serializer_class = ServiceRequestSerializer
    http_method_names = ['patch']

    def patch(self, request, *args, **kwargs):
        service_request = self.get_object()
        new_status = request.data.get('status')

        if request.user.role == 'manager':
            pass
        elif request.user.role == 'cleaner':
            assignment = Assignment.objects.filter(request=service_request, cleaner=request.user).first()
            if not assignment:
                return Response(
                    {'error': 'У вас нет прав на изменение этой заявки'},
                    status=status.HTTP_403_FORBIDDEN
                )
        else:
            return Response(
                {'error': 'У вас нет прав на изменение статуса'},
                status=status.HTTP_403_FORBIDDEN
            )

        if new_status:
            service_request.status = new_status
            service_request.save()

        serializer = self.get_serializer(service_request)
        return Response(serializer.data, status=status.HTTP_200_OK)


class CleanerListAPIView(generics.ListAPIView):
    """Список уборщиц (только менеджер)"""
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = UserSerializer

    def get_queryset(self):
        if self.request.user.role != 'manager':
            return User.objects.none()
        return User.objects.filter(role='cleaner')


class AssignmentCreateAPIView(generics.CreateAPIView):
    """Назначение уборщицы (только менеджер)"""
    permission_classes = [permissions.IsAuthenticated]
    queryset = Assignment.objects.all()
    serializer_class = AssignmentSerializer

    def create(self, request, *args, **kwargs):
        if request.user.role != 'manager':
            return Response(
                {'error': 'Только менеджер может назначать уборщиц'},
                status=status.HTTP_403_FORBIDDEN
            )

        request_id = request.data.get('request_id')
        cleaner_id = request.data.get('cleaner_id')

        if not request_id or not cleaner_id:
            return Response(
                {'error': 'Необходимо указать request_id и cleaner_id'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            service_request = ServiceRequest.objects.get(id=request_id)
            cleaner = User.objects.get(id=cleaner_id, role='cleaner')

            if Assignment.objects.filter(request=service_request).exists():
                return Response(
                    {'error': 'На эту заявку уже назначена уборщица'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            assignment = Assignment.objects.create(request=service_request, cleaner=cleaner)
            service_request.status = 'assigned'
            service_request.save()

            return Response({
                'assignment': {
                    'id': assignment.id,
                    'request_id': assignment.request.id,
                    'cleaner_id': assignment.cleaner.id,
                    'assigned_at': assignment.assigned_at
                },
                'request_status': service_request.status,
                'message': 'Уборщица успешно назначена'
            }, status=status.HTTP_201_CREATED)

        except ServiceRequest.DoesNotExist:
            return Response(
                {'error': f'Заявка с id={request_id} не найдена'},
                status=status.HTTP_404_NOT_FOUND
            )
        except User.DoesNotExist:
            return Response(
                {'error': f'Уборщица с id={cleaner_id} не найдена'},
                status=status.HTTP_404_NOT_FOUND
            )


# ========== УБОРЩИЦА ==========
class CleanerTasksAPIView(generics.ListAPIView):
    """Список заданий для уборщицы (только сама уборщица)"""
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ServiceRequestSerializer

    def get_queryset(self):
        if self.request.user.role != 'cleaner':
            return ServiceRequest.objects.none()
        assignments = Assignment.objects.filter(cleaner=self.request.user).values_list('request_id', flat=True)
        return ServiceRequest.objects.filter(id__in=assignments)