import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import linkedin_pw_apply as li  # noqa: E402


class _Dlg:
    def __init__(self, text):
        self.text = text

    def inner_text(self, timeout=0):
        return self.text


def test_failed_job_is_parked_after_limit():
    st = {}
    assert not li.job_exhausted(st, "1")
    assert li.record_job_failure(st, "1") == 1
    assert not li.job_exhausted(st, "1")
    assert li.record_job_failure(st, "1") == 2
    assert li.job_exhausted(st, "1")
    assert not li.job_exhausted(st, "2")


def test_failure_counts_survive_in_state_dict():
    st = {"applied_ids": [], "failed_ids": {"9": 5}}
    assert li.job_exhausted(st, "9")


def test_dialog_signature_detects_no_progress():
    assert li.dialog_signature(_Dlg(" Add work experience ")) == li.dialog_signature(_Dlg("Add work experience"))
    assert li.dialog_signature(_Dlg("Step 1")) != li.dialog_signature(_Dlg("Step 2"))
