import warnings
from datetime import timedelta
from io import BytesIO

from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from PIL import Image, UnidentifiedImageError
from rest_framework.exceptions import ValidationError

from gamification.services import award_points
from notifications.models import Notification

from .models import Challenge, Evidence, Review, Submission
from .permissions import challenges_for, reviewable_by

MAX_IMAGE_SIZE = 3 * 1024 * 1024
MAX_IMAGE_PIXELS = 16_000_000


def sanitize_image(upload):
    if upload.size > MAX_IMAGE_SIZE:
        raise ValidationError({"evidence": "Upload a JPEG or PNG under 3 MB."})
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(upload, formats=["JPEG", "PNG"]) as image:
                if image.width * image.height > MAX_IMAGE_PIXELS:
                    raise ValidationError(
                        {"evidence": "Image dimensions exceed the limit."}
                    )
                image.load()
                # Creating a new image strips metadata, including GPS and embedded profiles.
                clean = Image.new("RGB", image.size)
                clean.paste(image.convert("RGB"))
                clean.thumbnail((1600, 1600))
                buffer = BytesIO()
                clean.save(buffer, format="JPEG", quality=82)
                return buffer.getvalue()
    except (
        UnidentifiedImageError,
        Image.DecompressionBombError,
        Image.DecompressionBombWarning,
        OSError,
        ValueError,
    ):
        raise ValidationError({"evidence": "Upload a readable JPEG or PNG."}) from None


def challenge_period(challenge, today):
    if challenge.cadence == Challenge.Cadence.DAILY:
        return today
    if challenge.cadence == Challenge.Cadence.WEEKLY:
        return max(challenge.starts_on, today - timedelta(days=today.weekday()))
    return challenge.starts_on


@transaction.atomic
def submit_evidence(user, challenge_id, notes, image):
    # Serialize with edits or date changes to this challenge.
    challenge = get_object_or_404(
        challenges_for(user).select_for_update(), pk=challenge_id
    )
    today = timezone.localdate()
    if not challenge.starts_on <= today <= challenge.ends_on:
        raise ValidationError("This challenge is closed to submissions.")
    submission, created = Submission.objects.get_or_create(
        student=user,
        challenge=challenge,
        period_start=challenge_period(challenge, today),
        defaults={"notes": notes, "reward": challenge.reward},
    )
    if created:
        Evidence.objects.create(submission=submission, image=image)
    return submission, created


@transaction.atomic
def review_submission(reviewer, submission_id, decision, remarks):
    submission = get_object_or_404(
        reviewable_by(reviewer).select_for_update(of=("self",)),
        pk=submission_id,
    )
    if submission.status != Submission.Status.PENDING:
        if submission.status != decision:
            raise ValidationError(
                "This submission already has a different review decision."
            )
        return submission
    review = Review.objects.create(
        submission=submission, reviewer=reviewer, decision=decision, remarks=remarks
    )
    submission.status = decision
    submission.save(update_fields=["status"])
    if decision == Submission.Status.APPROVED:
        award_points(submission.student, submission.reward, submission=submission)
    Notification.objects.create(recipient=submission.student, review=review)
    return submission
