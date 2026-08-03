"""Smoke tests for the configuration module.

These also serve as a check that the ``src/`` layout is importable, i.e. that
the environment is set up correctly.
"""

from omlauncher import config


def test_time_bounds_match_task_specification():
    """The task mandates 0 <= start < stop < 5 over integers."""
    assert config.MIN_START_TIME == 0
    assert config.STOP_TIME_LIMIT_EXCLUSIVE == 5
    assert config.MAX_STOP_TIME == 4


def test_defaults_are_within_bounds():
    """Shipped defaults must themselves satisfy the mandated range."""
    assert config.MIN_START_TIME <= config.DEFAULT_START_TIME
    assert config.DEFAULT_START_TIME < config.DEFAULT_STOP_TIME
    assert config.DEFAULT_STOP_TIME < config.STOP_TIME_LIMIT_EXCLUSIVE


def test_project_root_resolves_to_repository_root():
    """PROJECT_ROOT should point at the directory containing pyproject.toml."""
    assert (config.PROJECT_ROOT / "pyproject.toml").is_file()
