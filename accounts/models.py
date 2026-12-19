from django.conf import settings
from django.db import models
from django.db.models.functions import Lower


class Account(models.Model):
    user = models.OneToOneField(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="account"
    )
    email = models.EmailField()
    verified_at = models.DateTimeField(null=True, blank=True)
    show_on_leaderboard = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(Lower("email"), name="accounts_unique_email_ci")
        ]
