import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.gh_reconcile import confirmed_for, parse_confirmation_subject  # noqa: E402


def test_parse_thank_you():
    assert parse_confirmation_subject("Thank you for applying to Coinbase") == "Coinbase"
    assert parse_confirmation_subject("Your application to Airbnb") == "Airbnb"


def test_security_code_and_rejection_are_not_confirmations():
    assert parse_confirmation_subject("Security code for your application to Affirm") is None
    assert parse_confirmation_subject("Update on your application to Acme") is None


def test_confirmed_for_loose_match():
    conf = [{"what": "DoorDash", "subject": "Thank you for applying to DoorDash"}]
    assert confirmed_for("doordashusa", conf)
    assert not confirmed_for("lyft", conf)


def test_confirmed_since_ignores_stale_email():
    from datetime import datetime
    from src.gh_reconcile import confirmed_since
    conf = [{"what": "Chime", "subject": "Thank you for applying to Chime", "date": "2026-12-27T07:49:00+00:00"}]
    assert not confirmed_since("chime", conf, datetime(2026, 12, 28, 0, 36))
    assert confirmed_since("chime", conf, datetime(2026, 12, 27, 7, 0))


def test_confirmed_since_needs_a_date():
    from datetime import datetime
    from src.gh_reconcile import confirmed_since
    conf = [{"what": "Chime", "subject": "Thank you for applying to Chime", "date": ""}]
    assert not confirmed_since("chime", conf, datetime(2026, 1, 1))


def test_company_confirmed_count_window_and_company():
    from datetime import datetime
    from src.gh_reconcile import company_confirmed_count
    now = datetime(2026, 12, 28, 12, 0)
    conf = [
        {"what": "Chime", "subject": "x", "date": "2026-12-28T00:44:00+00:00"},
        {"what": "Chime", "subject": "x", "date": "2026-12-27T21:12:00+00:00"},
        {"what": "Chime", "subject": "x", "date": "2026-10-01T00:00:00+00:00"},
        {"what": "Canonical", "subject": "x", "date": "2026-12-28T00:42:00+00:00"},
    ]
    assert company_confirmed_count("chime", conf, now, 30) == 2
    assert company_confirmed_count("canonical", conf, now, 30) == 1
    assert company_confirmed_count("lyft", conf, now, 30) == 0


def test_parse_received_your_role_application():
    assert parse_confirmation_subject("We've received your Software Engineer, Backend application for Tails") == "Tails"
