import os
import sys

os.environ.setdefault("GMAIL_APP_PASSWORD", "x")
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
import draft_hot_lead_replies as d  # noqa: E402


class FakeImap:
    def __init__(self, subjects):
        self.subjects = subjects

    def select(self, box, readonly=True):
        return "OK", [b"1"]

    def search(self, charset, query):
        return "OK", [b" ".join(str(i + 1).encode() for i in range(len(self.subjects)))]

    def fetch(self, num, spec):
        subj = self.subjects[int(num) - 1]
        return "OK", [(b"1 (BODY[HEADER.FIELDS (SUBJECT)] {1}", f"Subject: {subj}\r\n\r\n".encode()), b")"]


def test_existing_draft_with_same_subject_is_found():
    imap = FakeImap(["Re: Reminder - Phone Interview || Software Engineer"])
    assert d.has_draft(imap, "a@chime.com", "Re: Reminder - Phone Interview || Software Engineer")


def test_re_prefix_and_spacing_are_ignored():
    imap = FakeImap(["Reminder -  Phone Interview"])
    assert d.has_draft(imap, "a@chime.com", "Re: Reminder - Phone Interview")


def test_different_subject_is_not_a_duplicate():
    assert not d.has_draft(FakeImap(["Other role"]), "a@chime.com", "Re: Reminder - Phone Interview")


def test_no_drafts_means_no_duplicate():
    assert not d.has_draft(FakeImap([]), "a@chime.com", "Re: x")
