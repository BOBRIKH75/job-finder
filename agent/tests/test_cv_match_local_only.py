import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.cv_match import score_job  # noqa: E402

JD = "java spring boot microservices kafka aws backend"


def test_local_and_f2f_title_is_skipped():
    s, why = score_job("JAVA FULL STACK DEVELOPER (REACT / ANGULAR) - ONLY LOCAL & F2F MUST", JD)
    assert s < 0 and "local" in why[0]


def test_f2f_interview_title_is_skipped():
    assert score_job("AWS Cloud Engineer/ F2F interview", JD)[0] < 0


def test_remote_or_colorado_title_is_not_blocked():
    assert score_job("Senior Java Developer - Remote - local candidates preferred", JD)[0] > 0
    assert score_job("Java Backend Developer Denver, CO F2F", JD)[0] > 0


def test_plain_java_title_still_passes():
    assert score_job("Senior Java Backend Developer", JD)[0] > 0
