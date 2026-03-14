# VK CLI

Command-line client for vk.com (VKontakte) using Python and [vk_api](https://github.com/python273/vk_api).

## Installation (recommended: use a venv)

```bash
cd vk-cli
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
```

This installs project dependencies and dev tools (ruff, pytest, pytest-cov). To install only runtime dependencies:

```bash
pip install -e .
# or
pip install -r requirements.txt
```

## Token

The CLI uses a user access token.

**Interactive (recommended):** run `vk-cli auth`. It opens the VK authorization page in your browser; after you allow access, paste the token or the full URL from the address bar, and the token is saved.

**Manual:** get a token from the [OAuth URL](https://oauth.vk.com/authorize?client_id=6222115&display=page&redirect_uri=https://oauth.vk.com/blank.html&scope=wall,photos,friends,offline&response_type=token&v=5.199), then:
```bash
vk-cli login --token YOUR_TOKEN
# or paste the full redirect URL:
vk-cli login --url 'https://oauth.vk.com/blank.html#access_token=...'
```
Or set the environment variable: `export VK_TOKEN=YOUR_TOKEN`.

Config is stored in `~/.config/vk-cli/config.json` (or `$XDG_CONFIG_HOME/vk-cli/config.json`).

## Run

```bash
# if the package is installed (pip install -e .)
vk-cli --help

# without installing
python -m vk_cli --help
```

## --json option

For any command that returns data, you can get machine-readable JSON output:

```bash
vk-cli --json me
vk-cli --json wall -n 5
vk-cli --json post -m "Your message"
vk-cli --json search "query" --type users
```

Output is a single-line JSON. For `me` you get the profile object; for `wall` and `search`, an object with `items` and `count`; for `post`, an object with `post_id`.

## Commands

| Command | Description |
|--------|-------------|
| `vk-cli auth` | Open browser to authorize, then prompt to paste token/URL and save it |
| `vk-cli login` | Save token from args (`--token`, `--url`) or show help if no token set |
| `vk-cli me` | Current user profile |
| `vk-cli wall` | Recent wall posts (`--owner ID`, `--count`, `--offset`) |
| `vk-cli post -m "Text"` | Publish a post on your wall (or use `--owner ID` for a group) |
| `vk-cli search "query"` | Search users (default) |
| `vk-cli search "query" --type groups` | Search communities |
| `vk-cli search "query" --type wall` | Search your wall (use `--owner ID` for another wall; negative ID = group) |
| `vk-cli photos --owner ID` | List photo URLs from a wall/album (group: negative ID; use `--album` for album id or `wall`) |

### Examples

```bash
# your wall, 5 posts
vk-cli wall -n 5

# group wall (use negative ID for owner_id)
vk-cli wall --owner -12345678

# post to your wall
vk-cli post -m "Hello from CLI"

# search people
vk-cli search "John Doe" -n 20

# search communities
vk-cli search "Python" --type groups

# search a group wall by text
vk-cli search "python" --type wall --owner -12345678

# search a user's wall (use their numeric ID)
vk-cli search "topic" --type wall --owner 12345

# photo URLs from a group wall
vk-cli photos --owner -12345678

# photo URLs from a specific album (numeric album id)
vk-cli photos --owner -12345678 --album 123456789
```

## Development: lint and tests

Inside the virtual environment (after `pip install -e ".[dev]"`):

```bash
# linter (ruff)
ruff check vk_cli tests

# fix and format
ruff check vk_cli tests --fix && ruff format vk_cli tests

# tests
pytest

# tests with coverage
pytest --cov=vk_cli --cov-report=term-missing
```

## Dependencies

- Python 3.10+
- [vk_api](https://github.com/python273/vk_api)
- [click](https://click.palletsprojects.com/)
- dev: [ruff](https://docs.astral.sh/ruff/), [pytest](https://pytest.org/), pytest-cov
