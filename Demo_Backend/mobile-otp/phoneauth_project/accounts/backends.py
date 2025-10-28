from django.contrib.auth.backends import ModelBackend
from django.contrib.auth import get_user_model

UserModel = get_user_model()

class PhoneBackend(ModelBackend):
    """
    Authenticate using phone_number and password.
    Accepts either 'phone_number' kwarg or 'username' (for default forms).
    """
    def authenticate(self, request, username=None, password=None, phone_number=None, **kwargs):
        phone = phone_number or username
        if phone is None or password is None:
            return None
        try:
            user = UserModel.objects.get(phone_number=phone)
        except UserModel.DoesNotExist:
            return None
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None
