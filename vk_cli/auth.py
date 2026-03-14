"""Авторизация: получение API-сессии по токену или логину/паролю."""

import webbrowser

import vk_api

from .config import get_token, set_token

OAUTH_URL = (
    "https://oauth.vk.com/authorize?"
    "client_id=6222115&display=page"
    "&redirect_uri=https://oauth.vk.com/blank.html"
    "&scope=wall,photos,friends,offline&response_type=token&v=5.199"
)


def get_api():
    """Возвращает объект vk_api для вызова методов (wall, users, friends и т.д.)."""
    token = get_token()
    if not token:
        raise SystemExit(
            "Token not found. Set VK_TOKEN or run: vk-cli auth\n"
            f"Or get a token manually: {OAUTH_URL}"
        )
    # При работе только по токену auth() не вызываем: vk_api требует login в auth(),
    # а токен уже передаётся в конструктор и подставляется в запросы к API.
    vk_session = vk_api.VkApi(token=token)
    return vk_session.get_api()


def save_token_from_url(url_or_fragment: str) -> None:
    """
    Из фрагмента URL после редиректа oauth.vk.com/blank.html#access_token=... извлекает токен и сохраняет.
    """
    if "access_token=" in url_or_fragment:
        part = url_or_fragment.split("access_token=")[-1]
        token = part.split("&")[0].strip()
        if token:
            set_token(token)
            return
    raise ValueError("В строке не найден access_token")


def open_oauth_in_browser() -> None:
    """Открывает страницу авторизации VK в браузере по умолчанию."""
    webbrowser.open(OAUTH_URL)
