import pytest

from heston_project.heston.pricing import heston_call_price


def test_heston_pricing_placeholder_raises() -> None:
    with pytest.raises(NotImplementedError):
        heston_call_price()
