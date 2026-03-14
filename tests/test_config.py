"""Тесты для vk_cli.config."""

import vk_cli.config as config


def test_ensure_config_dir_creates_dir(tmp_config_dir):
    config.ensure_config_dir()
    assert tmp_config_dir.exists()
    assert tmp_config_dir.is_dir()


def test_load_config_empty(tmp_config_dir):
    assert config.load_config() == {}


def test_save_and_load_config(tmp_config_dir):
    data = {"access_token": "test_token_123"}
    config.save_config(data)
    assert config.load_config() == data


def test_get_token_from_env(monkeypatch, tmp_config_dir):
    monkeypatch.setenv("VK_TOKEN", "env_token")
    assert config.get_token() == "env_token"


def test_get_token_from_config(tmp_config_dir):
    config.save_config({"access_token": "file_token"})
    assert config.get_token() == "file_token"


def test_env_overrides_config(monkeypatch, tmp_config_dir):
    config.save_config({"access_token": "file_token"})
    monkeypatch.setenv("VK_TOKEN", "env_token")
    assert config.get_token() == "env_token"


def test_get_token_empty(tmp_config_dir, no_token):
    assert config.get_token() is None


def test_set_token(tmp_config_dir):
    config.set_token("new_token")
    assert config.load_config().get("access_token") == "new_token"
