import logging
import smtplib
from functools import partial

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import (
    PasswordResetTokenGenerator,
    default_token_generator,
)
from django.core.mail import send_mail
from django.db import transaction
from django.utils import timezone

from .models import Account

User = get_user_model()
logger = logging.getLogger(__name__)


class VerificationTokenGenerator(PasswordResetTokenGenerator):
    key_salt = "accounts.email_verification"

    def _make_hash_value(self, user, timestamp):
        return f"{super()._make_hash_value(user, timestamp)}:{user.account.email}:{user.account.verified_at}"


verification_tokens = VerificationTokenGenerator()


def send_account_link(user, purpose):
    if purpose == "verify":
        token = verification_tokens.make_token(user)
        subject = "Verify your Prakruthi email"
    else:
        token = default_token_generator.make_token(user)
        subject = "Reset your Prakruthi password"
    link = (
        f"{settings.PUBLIC_APP_URL.rstrip('/')}/{purpose}?user={user.pk}&token={token}"
    )
    try:
        send_mail(subject, link, settings.DEFAULT_FROM_EMAIL, [user.account.email])
    except (smtplib.SMTPException, OSError):
        logger.warning("Account email delivery failed", extra={"purpose": purpose})


@transaction.atomic
def register(username, email, password):
    user = User.objects.create_user(
        username=username, email=email, password=password, is_active=False
    )
    Account.objects.create(user=user, email=email)
    transaction.on_commit(partial(send_account_link, user, "verify"), robust=True)
    return user


@transaction.atomic
def verify_email(user_id, token):
    user = (
        User.objects.select_for_update()
        .filter(pk=user_id, account__isnull=False)
        .first()
    )
    if (
        user is None
        or user.account.verified_at
        or not verification_tokens.check_token(user, token)
    ):
        return False
    account = user.account
    account.verified_at = timezone.now()
    account.save(update_fields=["verified_at"])
    user.is_active = True
    user.save(update_fields=["is_active"])
    return True


@transaction.atomic
def reset_password(user_id, token, password):
    user = User.objects.select_for_update().filter(pk=user_id, is_active=True).first()
    if user is None or not default_token_generator.check_token(user, token):
        return False
    user.set_password(password)
    user.save(update_fields=["password"])
    return True
