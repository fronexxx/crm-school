from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework.validators import UniqueValidator

from apps.user.models import UserModel
from core.constants.choices import StatusChoices


class UserSerializer(serializers.ModelSerializer):
    total = serializers.IntegerField(read_only=True)
    statistic = serializers.SerializerMethodField()

    email = serializers.EmailField(
        max_length=255,
        error_messages={
            'required': 'Email is required.',
            'blank': 'Email is required.',
            'null': 'Email is required.',
            'invalid': 'Enter a valid email.',
            'max_length': 'Email must be at most 255 characters',
        },
        validators=[UniqueValidator(
            queryset=UserModel.objects.all(),
            message='A manager with that email already exists.',
        )]
    )

    first_name = serializers.CharField(
        max_length=255,
        error_messages={
            'required': 'Name is required.',
            'blank': 'Name is required.',
            'null': 'Name is required.',
            'max_length': 'Name must be at most 255 characters',

        }
    )

    last_name = serializers.CharField(
        max_length=255,
        error_messages={
            'required': 'Surname is required.',
            'blank': 'Surname is required.',
            'null': 'Surname is required.',
            'max_length': 'Surname must be at most 255 characters',
        }
    )

    class Meta:
        model = UserModel
        fields = ('id','email', 'first_name', 'last_name', 'is_banned', 'role' ,'is_active', 'last_login', 'total', 'statistic', 'created_at', 'updated_at')
        read_only_fields = ('is_active', 'is_banned', 'last_login', 'created_at', 'updated_at', 'role')

    def get_statistic(self, obj):
        if not hasattr(obj, 'total'):
            return None

        return {status: getattr(obj, f'count_{status}') for status in StatusChoices.values}

    def create(self, validated_data):
        return UserModel.objects.create_user(**validated_data)

class SetPasswordSerializer(serializers.Serializer):
    password = serializers.CharField(min_length=4, max_length=64, write_only=True)
    confirm_password = serializers.CharField(min_length=4, max_length=64, write_only=True)

    def validate(self, attrs):
        password = attrs.get('password')
        confirm_password = attrs.get('confirm_password')

        if password != confirm_password:
            raise serializers.ValidationError({'password': 'Passwords do not match'})
        validate_password(password)
        return attrs

