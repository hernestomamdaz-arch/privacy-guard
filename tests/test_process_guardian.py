import psutil

from endpoint.process_guardian import is_suspicious_process


def test_no_se_marca_a_si_mismo():
    assert is_suspicious_process(psutil.Process()) == (False, None)
