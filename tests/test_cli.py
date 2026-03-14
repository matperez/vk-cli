"""Тесты для CLI (click)."""

import json
from unittest.mock import patch

import pytest
from click.testing import CliRunner
from vk_cli.main import cli


@pytest.fixture
def runner():
    return CliRunner()


def test_cli_help(runner):
    result = runner.invoke(cli, ["--help"])
    assert result.exit_code == 0
    assert "VK CLI" in result.output
    assert "wall" in result.output
    assert "login" in result.output
    assert "auth" in result.output


def test_auth_opens_browser_and_saves_token(runner, tmp_config_dir):
    import vk_cli.config as config

    with patch("vk_cli.main.open_oauth_in_browser"):
        result = runner.invoke(cli, ["auth"], input="pasted_token_xyz\n")
    assert result.exit_code == 0
    assert "Токен сохранён" in result.output or "saved" in result.output.lower()
    assert config.get_token() == "pasted_token_xyz"


def test_auth_saves_token_from_pasted_url(runner, tmp_config_dir):
    import vk_cli.config as config

    url = "https://oauth.vk.com/blank.html#access_token=from_url_abc&expires_in=86400"
    with patch("vk_cli.main.open_oauth_in_browser"):
        result = runner.invoke(cli, ["auth"], input=url + "\n")
    assert result.exit_code == 0
    assert config.get_token() == "from_url_abc"


def test_login_without_token_shows_hint(runner, tmp_config_dir, no_token):
    result = runner.invoke(cli, ["login"])
    assert result.exit_code == 0
    assert "Токен не задан" in result.output or "oauth.vk.com" in result.output


def test_login_saves_token(runner, tmp_config_dir):
    result = runner.invoke(cli, ["login", "--token", "saved_token_xyz"])
    assert result.exit_code == 0
    assert "сохранён" in result.output.lower()
    import vk_cli.config as config

    assert config.get_token() == "saved_token_xyz"


def test_login_with_url_fragment(runner, tmp_config_dir):
    result = runner.invoke(
        cli,
        [
            "login",
            "--url",
            "https://oauth.vk.com/blank.html#access_token=url_token_123&expires_in=86400",
        ],
    )
    assert result.exit_code == 0
    import vk_cli.config as config

    assert config.get_token() == "url_token_123"


def test_me_without_token_exits(runner, tmp_config_dir, no_token):
    result = runner.invoke(cli, ["me"])
    assert result.exit_code != 0
    assert "Токен" in result.output or "token" in result.output.lower()


def test_me_with_token_succeeds(runner, tmp_config_dir, fake_vk_api):
    import vk_cli.config as config

    config.set_token("test")
    fake_vk_api.users.get.return_value = [
        {"id": 1, "first_name": "Test", "last_name": "User", "status": "Hello"},
    ]
    result = runner.invoke(cli, ["me"])
    assert result.exit_code == 0
    assert "Test" in result.output
    assert "User" in result.output


def test_wall_without_token_exits(runner, tmp_config_dir, no_token):
    result = runner.invoke(cli, ["wall"])
    assert result.exit_code != 0


def test_wall_with_token_returns_posts(runner, tmp_config_dir, fake_vk_api):
    import vk_cli.config as config

    config.set_token("test")
    fake_vk_api.wall.get.return_value = {
        "items": [
            {"id": 1, "text": "First post", "date": 1234567890},
            {"id": 2, "text": "Second post", "date": 1234567891},
        ],
    }
    result = runner.invoke(cli, ["wall", "-n", "2"])
    assert result.exit_code == 0
    assert "First post" in result.output
    assert "Second post" in result.output


def test_version(runner):
    result = runner.invoke(cli, ["--version"])
    assert result.exit_code == 0
    assert "0.1.0" in result.output


def test_me_json_output(runner, tmp_config_dir, fake_vk_api):
    import vk_cli.config as config

    config.set_token("test")
    fake_vk_api.users.get.return_value = [
        {"id": 42, "first_name": "Иван", "last_name": "Петров", "status": "Привет"},
    ]
    result = runner.invoke(cli, ["--json", "me"])
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert data["id"] == 42
    assert data["first_name"] == "Иван"
    assert data["last_name"] == "Петров"


def test_wall_json_output(runner, tmp_config_dir, fake_vk_api):
    import vk_cli.config as config

    config.set_token("test")
    fake_vk_api.wall.get.return_value = {
        "items": [
            {"id": 1, "text": "Post one", "date": 1234567890},
        ],
    }
    result = runner.invoke(cli, ["--json", "wall", "-n", "1"])
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert "items" in data
    assert len(data["items"]) == 1
    assert data["items"][0]["text"] == "Post one"


def test_post_json_output(runner, tmp_config_dir, fake_vk_api):
    import vk_cli.config as config

    config.set_token("test")
    fake_vk_api.wall.post.return_value = 999
    result = runner.invoke(cli, ["--json", "post", "-m", "Hello"])
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert data["post_id"] == 999


def test_search_json_output(runner, tmp_config_dir, fake_vk_api):
    import vk_cli.config as config

    config.set_token("test")
    fake_vk_api.users.search.return_value = {"items": [{"id": 1, "first_name": "A", "last_name": "B"}]}
    result = runner.invoke(cli, ["--json", "search", "query", "--type", "users"])
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert data["type"] == "users"
    assert data["count"] == 1
    assert data["items"][0]["id"] == 1


def test_search_wall_with_owner(runner, tmp_config_dir, fake_vk_api):
    import vk_cli.config as config

    config.set_token("test")
    fake_vk_api.wall.search.return_value = {
        "count": 1,
        "items": [{"id": 100, "text": "Post on group wall", "date": 1234567890}],
    }
    result = runner.invoke(cli, ["search", "test", "--type", "wall", "--owner", "-12345678"])
    assert result.exit_code == 0
    assert "Post on group wall" in result.output
    fake_vk_api.wall.search.assert_called_once()
    call_kwargs = fake_vk_api.wall.search.call_args[1]
    assert call_kwargs["owner_id"] == -12345678
    assert call_kwargs["query"] == "test"


def test_photos_outputs_urls(runner, tmp_config_dir, fake_vk_api):
    import vk_cli.config as config

    config.set_token("test")
    fake_vk_api.photos.get.return_value = {
        "items": [
            {"id": 1, "sizes": [{"url": "https://example.com/photo1.jpg", "width": 604}]},
            {"id": 2, "sizes": [{"url": "https://example.com/photo2.jpg", "width": 130}]},
        ],
    }
    result = runner.invoke(cli, ["photos", "--owner", "-12345678", "-n", "2"])
    assert result.exit_code == 0
    assert "https://example.com/photo1.jpg" in result.output
    assert "https://example.com/photo2.jpg" in result.output
    fake_vk_api.photos.get.assert_called_once()
    call_kwargs = fake_vk_api.photos.get.call_args[1]
    assert call_kwargs["owner_id"] == -12345678
    assert call_kwargs["album_id"] == "wall"


def test_photos_json_output(runner, tmp_config_dir, fake_vk_api):
    import vk_cli.config as config

    config.set_token("test")
    fake_vk_api.photos.get.return_value = {
        "items": [{"id": 1, "sizes": [{"url": "https://cdn.example/1.jpg", "width": 604}]}],
    }
    result = runner.invoke(cli, ["photos", "--owner", "-1", "--json"])
    assert result.exit_code == 0
    data = json.loads(result.output)
    assert data["count"] == 1
    assert data["items"][0]["id"] == 1
    assert data["items"][0]["url"] == "https://cdn.example/1.jpg"
