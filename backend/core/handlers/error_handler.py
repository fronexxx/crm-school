from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler

def error_handler(exc: Exception, context: dict):
    handlers = {
        "JWTException": _jwt_validation_exception_handler,
        "ActionTokenException": _action_token_exception_handler
    }

    response = exception_handler(exc, context)

    exc_class = exc.__class__.__name__

    if exc_class in handlers:
        return handlers[exc_class](exc, context)

    return response

def _jwt_validation_exception_handler(exc, context):
    return Response({'detail': 'JWT is expired or invalid'}, status.HTTP_401_UNAUTHORIZED)

def _action_token_exception_handler(exc, context):
    return Response({'detail': 'Action token is expired or invalid'}, status.HTTP_400_BAD_REQUEST)
