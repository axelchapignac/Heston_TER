import pytest

from heston_project.simulation.paths import simulate_heston_paths


def test_simulation_placeholder_raises() -> None:
    with pytest.raises(NotImplementedError):
        simulate_heston_paths()
