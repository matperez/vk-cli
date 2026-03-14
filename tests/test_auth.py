"""Тесты для vk_cli.auth."""

import pytest
import vk_cli.auth as auth
import vk_cli.config as config


def test_save_token_from_url(tmp_config_dir):
    url = "https://oauth.vk.com/blank.html#access_token=abc123&expires_in=86400"
    auth.save_token_from_url(url)
    assert config.get_token() == "abc123"


def test_save_token_from_fragment_only(tmp_config_dir):
    auth.save_token_from_url("access_token=xyz789&expires_in=0")
    assert config.get_token() == "xyz789"


def test_save_token_from_url_invalid():
    with pytest.raises(ValueError, match="не найден access_token"):
        auth.save_token_from_url("https://example.com#no_token_here")


def test_get_api_requires_token(tmp_config_dir, no_token):
    with pytest.raises(SystemExit):
        auth.get_api()


def test_get_api_returns_api_with_valid_token(tmp_config_dir, fake_vk_api):
    config.set_token("valid_token")
    api = auth.get_api()
    assert api is fake_vk_api
