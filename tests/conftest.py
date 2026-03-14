"""Pytest fixtures: временный конфиг и моки для VK API."""

from unittest.mock import MagicMock

import pytest


@pytest.fixture
def tmp_config_dir(tmp_path, monkeypatch):
    """Подменяет директорию конфига на временную для тестов."""
    config_dir = tmp_path / "vk-cli"
    config_dir.mkdir()
    config_file = config_dir / "config.json"

    import vk_cli.config as config_module

    monkeypatch.setattr(config_module, "CONFIG_DIR", config_dir)
    monkeypatch.setattr(config_module, "CONFIG_FILE", config_file)
    return config_dir


@pytest.fixture
def no_token(monkeypatch):
    """Убирает VK_TOKEN из окружения и очищает конфиг от токена."""
    monkeypatch.delenv("VK_TOKEN", raising=False)
    return None


@pytest.fixture
def fake_vk_api(monkeypatch):
    """Подменяет vk_api.VkApi на мок (для тестов get_api без реального запроса)."""
    mock_session = MagicMock()
    mock_api = MagicMock()
    mock_session.get_api.return_value = mock_api
    mock_session.auth.return_value = None

    def make_vk_api(*args, **kwargs):
        return mock_session

    import vk_api

    monkeypatch.setattr(vk_api, "VkApi", make_vk_api)
    return mock_api
