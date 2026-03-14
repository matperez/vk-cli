---
name: vk-cli
description: Work with the vk-cli project — VK.com CLI in Python (vk_api, click). Use when modifying vk-cli, adding commands, fixing auth, or answering questions about this codebase.
---

# vk-cli Agent Skill

## Project layout

- `vk_cli/` — main package: `main.py` (click CLI), `auth.py` (token, OAUTH_URL, get_api), `config.py` (get_token, set_token, CONFIG_FILE).
- `tests/` — pytest; `conftest.py` has `tmp_config_dir`, `no_token`, `fake_vk_api` (mocks vk_api.VkApi).
- Config: `~/.config/vk-cli/config.json` or env `VK_TOKEN`. Token in config key `access_token`.

## Auth (critical)

- **Token-only:** Use `VkApi(token=token)` and `get_api()` only. Do **not** call `auth()` or `auth(token_only=True)` — vk_api requires `self.login` and raises `LoginRequired` when only token is passed.
- OAuth URL is in `auth.OAUTH_URL`. Interactive flow: `vk-cli auth` opens browser, prompts for token/URL, saves via `set_token` or `save_token_from_url`.

## Commands

- `auth` — open browser, prompt for token/URL, save.
- `login` — save token from `--token` or `--url`; no args = show hint.
- `me`, `wall`, `post`, `search`, `photos` — need token via `get_api()`. Search: `--type users|groups|wall`; for wall, `--owner ID` (0 = current user, negative = group). Photos: `--owner` (required; negative = group), `--album` (default wall), outputs best-size URL per photo.
- Global `--json` for machine-readable output (ctx.parent.obj["json"]).

## VK API limits

- No global “search all posts” in public API. Only `wall.search(owner_id, query)` (one wall) and `newsfeed.search` (user feed; not in CLI yet). Web search/statuses is not in API.
- wall.search: max 100 per request; use `--offset` for pagination.

## Dev workflow

- Venv: `python3 -m venv .venv`, `pip install -e ".[dev]"`.
- Lint: `ruff check vk_cli tests && ruff format vk_cli tests`.
- Tests: `pytest`. Use `tmp_config_dir` so config doesn’t touch real config; use `fake_vk_api` so no real VK calls.
