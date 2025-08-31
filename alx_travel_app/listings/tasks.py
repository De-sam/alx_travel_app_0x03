from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from .models import Payment, Booking


@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=True, retry_kwargs={"max_retries": 3})
def send_payment_confirmation(payment_id: int) -> str:
    """
    Sends an email after a successful payment verification.
    """
    payment = Payment.objects.select_related("booking", "booking__user").get(id=payment_id)
    booking = payment.booking
    user = getattr(booking, "user", None)

    recipient = getattr(user, "email", None)
    if not recipient:
        return f"[{timezone.now()}] Payment {payment_id}: no recipient email; skipped."

    subject = "Booking Payment Confirmation"
    message = (
        f"Hello {getattr(user, 'get_full_name', lambda: 'Customer')()},\n\n"
        f"Your payment for booking {getattr(booking, 'reference', booking.id)} was successful.\n\n"
        "Thank you for choosing our service!"
    )
    from_email = getattr(settings, "DEFAULT_FROM_EMAIL", "no-reply@travelapp.local")
    send_mail(subject, message, from_email, [recipient], fail_silently=False)
    return f"[{timezone.now()}] Payment {payment_id}: email sent to {recipient}"


@shared_task(bind=True, autoretry_for=(Exception,), retry_backoff=True, retry_kwargs={"max_retries": 3})
def send_booking_confirmation(booking_id: int) -> str:
    """
    Sends an email immediately after a booking is created (regardless of payment).
    """
    booking = Booking.objects.select_related("user").get(id=booking_id)
    user = getattr(booking, "user", None)

    # Try booking.user.email first; optionally fall back to a booking.email field if you have one
    recipient = getattr(user, "email", None) or getattr(booking, "email", None)
    if not recipient:
        return f"[{timezone.now()}] Booking {booking_id}: no recipient email; skipped."

    subject = "Your Booking Confirmation"
    message = (
        f"Hello {getattr(user, 'get_full_name', lambda: 'Customer')()},\n\n"
        f"Your booking (Ref: {getattr(booking, 'reference', booking.id)}) has been received.\n"
        f"Destination: {getattr(booking, 'destination', 'N/A')}\n"
        f"Check-in: {getattr(booking, 'check_in', 'N/A')}\n"
        f"Check-out: {getattr(booking, 'check_out', 'N/A')}\n\n"
        f"Thanks for booking with us!"
    )
    from_email = getattr(settings, "DEFAULT_FROM_EMAIL", "no-reply@travelapp.local")
    send_mail(subject, message, from_email, [recipient], fail_silently=False)
    return f"[{timezone.now()}] Booking {booking_id}: confirmation email sent to {recipient}"
