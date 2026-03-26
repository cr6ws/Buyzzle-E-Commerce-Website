from django.contrib.auth.decorators import user_passes_test
from django.urls import reverse_lazy

def staff_member_required_custom(view_func):
    actual_decorator = user_passes_test(
        lambda u: u.is_active and u.is_staff,
        login_url=reverse_lazy('admin_login')
    )
    return actual_decorator(view_func)