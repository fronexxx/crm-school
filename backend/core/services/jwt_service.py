from typing import Type

from django.contrib.auth import get_user_model
from rest_framework.generics import get_object_or_404
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import Token, BlacklistMixin

from core.enums.action_token_enum import ActionTokenEnum
from core.exceptions.jwt_exception import ActionTokenException

UserModel = get_user_model()
ActionTokenType = Type[BlacklistMixin | Token]

class ActionToken(BlacklistMixin, Token):
    pass

class ActivateToken(ActionToken):
    token_type = ActionTokenEnum.ACTIVATE.token_type
    lifetime = ActionTokenEnum.ACTIVATE.lifetime

class RecoveryToken(ActionToken):
    token_type = ActionTokenEnum.RECOVERY.token_type
    lifetime = ActionTokenEnum.RECOVERY.lifetime

class JWTService:
    @staticmethod
    def create_token(user, token_class: ActionTokenType):
        return token_class.for_user(user)

    @staticmethod
    def verify_token(token, token_class: ActionTokenType):
        try:
            token_res = token_class(token)
            token_res.check_blacklist()
        except TokenError as e:
            raise ActionTokenException from e

        user_id = token_res.payload.get('user_id')

        user = get_object_or_404(UserModel.objects.select_for_update(), id=user_id)

        return user, token_res



