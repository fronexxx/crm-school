from django.contrib.auth import get_user_model
from django.db.transaction import atomic
from rest_framework import status
from rest_framework.exceptions import ValidationError
from rest_framework.generics import GenericAPIView, RetrieveAPIView, ListCreateAPIView
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response

from apps.user.pagination import ManagersPagePagination
from apps.user.permissions import IsAdmin
from apps.user.serializer import UserSerializer, SetPasswordSerializer
from core.constants.choices import RoleChoices
from core.services.jwt_service import JWTService, ActivateToken, RecoveryToken

UserModel = get_user_model()


class ListCreateManagersView(ListCreateAPIView):
    queryset = UserModel.objects.all()
    serializer_class = UserSerializer
    permission_classes = (IsAdmin, )
    pagination_class = ManagersPagePagination

    def get_queryset(self):
        return UserModel.objects.with_total().order_by('-created_at')


class BanManagerView(GenericAPIView):
    permission_classes = (IsAdmin, )
    serializer_class = UserSerializer

    def get_queryset(self):
        return UserModel.objects.exclude(pk=self.request.user.id)

    def patch(self, request, *args, **kwargs):
        user = self.get_object()

        if user.is_banned:
            raise ValidationError('This manager is already banned')

        if not user.is_active:
            raise ValidationError('You are unable to ban this manager because he is not activated yet!')



        if not user.is_banned and user.is_active:
            user.is_banned = True
            user.is_active = False
            user.save()

        serializer = UserSerializer(user)
        return Response(serializer.data, status=status.HTTP_200_OK)


class UnbanManagerView(GenericAPIView):
    permission_classes = (IsAdmin, )
    serializer_class = UserSerializer
    def get_queryset(self):
        return UserModel.objects.exclude(pk=self.request.user.id)

    def patch(self, request, *args, **kwargs):
        user = self.get_object()
        if not user.is_active and not user.is_banned:
            raise ValidationError('This manager has not been activated yet.')

        if user.is_active and not user.is_banned:
            raise ValidationError('This manager has not been banned.')

        user.is_banned = False
        user.is_active = True
        user.save()

        serializer = UserSerializer(user)
        return Response(serializer.data, status=status.HTTP_200_OK)

class ActivationTokenView(GenericAPIView):
    permission_classes = (IsAdmin, )
    queryset = UserModel.objects.filter(role=RoleChoices.MANAGER)

    def post(self, request, *args, **kwargs):
        user = self.get_object()

        if user.is_banned:
            raise ValidationError('The manager is banned!!!')

        if user.is_active:
            raise ValidationError('The manager has already been activated')


        token = JWTService.create_token(user, ActivateToken)
        return Response({'token': str(token)}, status=status.HTTP_200_OK)

class ManagerActivateView(GenericAPIView):
    permission_classes = (AllowAny, )
    authentication_classes = []

    @atomic
    def post(self, request, token):
        serializer = SetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user, token_obj = JWTService.verify_token(token, ActivateToken)

        if user.is_banned:
            raise ValidationError('The manager is banned!!!')

        if user.is_active:
            raise ValidationError('The manager is already activated!!!')


        password = serializer.validated_data['password']
        user.set_password(password)
        user.is_active = True
        user.save()

        token_obj.blacklist()
        return Response(status=status.HTTP_204_NO_CONTENT)

class ManagerRecoveryTokenView(GenericAPIView):
    permission_classes = (IsAdmin, )
    queryset = UserModel.objects.all()

    def post(self, request, *args, **kwargs):
        user = self.get_object()

        if user.is_banned:
            raise ValidationError('The manager is banned!!!')
        if not user.is_active:
            raise ValidationError('The manager is not activated!!!')

        recovery_token = JWTService.create_token(user, RecoveryToken)
        return Response({'recovery_token': str(recovery_token)}, status=status.HTTP_200_OK)

class ManagerRecoveryPasswordView(GenericAPIView):
    permission_classes = (AllowAny, )
    serializer_class = SetPasswordSerializer
    authentication_classes = []

    @atomic
    def post(self, request, recovery_token):
        serializer = self.serializer_class(data=request.data)
        serializer.is_valid(raise_exception=True)

        user, token_obj = JWTService.verify_token(recovery_token, RecoveryToken)

        if user.is_banned:
            raise ValidationError('The manager is banned!!!')

        if not user.is_active:
            raise ValidationError('The manager has not been activated yet!!!')

        password = serializer.validated_data['password']
        user.set_password(password)
        user.save()

        token_obj.blacklist()
        return Response(status=status.HTTP_204_NO_CONTENT)

class VerifyActionTokenView(GenericAPIView):
    permission_classes = (AllowAny, )
    authentication_classes = []

    @atomic
    def post(self, request, *args, **kwargs):
        token = request.data.get('token')
        token_type = request.data.get('token_type')

        if token_type == 'activate':
            token_class = ActivateToken
        elif token_type == 'recovery':
            token_class = RecoveryToken
        else:
            raise ValidationError('Invalid token type')

        user, token_obj = JWTService.verify_token(token, token_class)

        if user.is_banned:
            raise ValidationError('The manager is banned!')

        if token_type == 'activate' and user.is_active:
            raise ValidationError('The manager is already activated!')

        if token_type == 'recovery' and not user.is_active:
            raise ValidationError('The manager has not been activated yet!')

        return Response(status=status.HTTP_200_OK)
class SelfManagerView(RetrieveAPIView):
    permission_classes = (IsAuthenticated, )
    serializer_class = UserSerializer

    def get_object(self):
        return self.request.user





