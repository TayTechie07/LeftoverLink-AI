"""Send a real email notification to a receiver (prototype).

Nothing secret lives in this file. Everything is read from environment
variables set in the backend project on Vercel:

  Option 1 (Resend):      RESEND_API_KEY, EMAIL_FROM (optional)
  Option 2 (Gmail SMTP):  SMTP_USER, SMTP_PASSWORD (a Gmail app password)

  Receiver inboxes:       RECEIVER_EMAIL_1, RECEIVER_EMAIL_2, RECEIVER_EMAIL_3
                          or one DEMO_RECEIVER_EMAIL used for every receiver
"""

import json
import os
import smtplib
import urllib.request
from email.message import EmailMessage


def _receiver_email(receiver_id: int) -> str:
    return (
        os.getenv(f"RECEIVER_EMAIL_{receiver_id}", "").strip()
        or os.getenv("DEMO_RECEIVER_EMAIL", "").strip()
    )


def _build_message(receiver_name: str, donation: dict) -> tuple[str, str]:
    subject = (
        f"[LeftoverLink demo] Food donation for {receiver_name}: "
        f"{donation.get('food_name', 'food')}"
    )

    body = f"""Hello {receiver_name},

A new surplus food donation is available through LeftoverLink AI.

Food: {donation.get('food_name')}
Servings: {donation.get('quantity')}
Cooked at: {donation.get('cooked_at')}
Storage: {donation.get('storage_method')} ({donation.get('storage_temperature_c')} °C)
Pickup deadline: {donation.get('pickup_deadline')}
Donor location: {donation.get('donor_location')}
Notes: {donation.get('description') or 'None'}

Safety assessment: {donation.get('safety_status')}
This is a preliminary rule-based assessment. Please verify the food
yourself before accepting it.

This message comes from a hackathon prototype (demo). It is not a
real donation request.
"""
    return subject, body


def _send_with_resend(to: str, subject: str, body: str) -> None:
    request = urllib.request.Request(
        "https://api.resend.com/emails",
        data=json.dumps(
            {
                "from": os.getenv(
                    "EMAIL_FROM", "LeftoverLink <onboarding@resend.dev>"
                ),
                "to": [to],
                "subject": subject,
                "text": body,
            }
        ).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {os.getenv('RESEND_API_KEY')}",
            "Content-Type": "application/json",
            "User-Agent": "leftoverlink-prototype/1.0",
        },
        method="POST",
    )

    with urllib.request.urlopen(request, timeout=10):
        pass


def _send_with_smtp(to: str, subject: str, body: str) -> None:
    user = os.getenv("SMTP_USER", "")
    password = os.getenv("SMTP_PASSWORD", "")

    message = EmailMessage()
    message["From"] = os.getenv("EMAIL_FROM", user)
    message["To"] = to
    message["Subject"] = subject
    message.set_content(body)

    with smtplib.SMTP_SSL("smtp.gmail.com", 465, timeout=10) as server:
        server.login(user, password)
        server.send_message(message)


def send_donation_email(
    receiver_id: int,
    receiver_name: str,
    donation: dict,
) -> str:
    """Return one of: sent, not_configured, no_receiver_email, failed."""

    use_resend = bool(os.getenv("RESEND_API_KEY"))
    use_smtp = bool(os.getenv("SMTP_USER") and os.getenv("SMTP_PASSWORD"))

    if not use_resend and not use_smtp:
        return "not_configured"

    to = _receiver_email(receiver_id)

    if not to:
        return "no_receiver_email"

    subject, body = _build_message(receiver_name, donation)

    try:
        if use_resend:
            _send_with_resend(to, subject, body)
        else:
            _send_with_smtp(to, subject, body)
    except Exception as error:  # never break the donation workflow
        print("EMAIL ERROR:", repr(error))
        return "failed"

    return "sent"
