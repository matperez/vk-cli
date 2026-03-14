"""Точка входа CLI."""

import json

import click

from . import __version__
from .auth import get_api, open_oauth_in_browser, save_token_from_url
from .config import get_token, set_token


def _json_output(data: dict | list) -> None:
    click.echo(json.dumps(data, ensure_ascii=False, indent=None))


def _best_photo_url(photo: dict) -> str | None:
    """Из объекта фото возвращает URL лучшего размера (sizes или photo_*)."""
    sizes = photo.get("sizes") or []
    if sizes:
        by_width = sorted(sizes, key=lambda s: s.get("width", 0) or 0, reverse=True)
        for s in by_width:
            if s.get("url"):
                return s["url"]
    for key in ("photo_2560", "photo_1280", "photo_807", "photo_604", "photo_130", "photo_75"):
        if photo.get(key):
            return photo[key]
    return None


@click.group()
@click.option(
    "--json",
    "output_json",
    is_flag=True,
    help="Машиночитаемый вывод в формате JSON.",
)
@click.version_option(version=__version__)
@click.pass_context
def cli(ctx: click.Context, output_json: bool):
    """VK CLI — консольный клиент для vk.com."""
    ctx.ensure_object(dict)
    ctx.obj["json"] = output_json


@cli.command()
def auth():
    """Открыть браузер для авторизации, дождаться ввода токена или URL и сохранить его."""
    open_oauth_in_browser()
    click.echo("Браузер открыт. Войдите и разрешите доступ, затем скопируйте токен или весь URL из адресной строки.")
    value = click.prompt("Вставьте токен или URL", type=str, default="").strip()
    if not value:
        click.echo("Ничего не введено, выход.")
        raise SystemExit(1)
    if "access_token=" in value:
        try:
            save_token_from_url(value)
            click.echo("Токен сохранён из URL.")
        except ValueError as e:
            raise SystemExit(str(e)) from e
    else:
        set_token(value)
        click.echo("Токен сохранён.")


@cli.command()
@click.option("--token", "-t", help="Access token (сохранить в конфиг)")
@click.option("--url", help="URL или фрагмент после редиректа (из него извлечь access_token)")
def login(token: str | None, url: str | None):
    """Сохранить токен (в конфиг). Без аргументов — показать, есть ли сохранённый токен."""
    if token:
        set_token(token)
        click.echo("Токен сохранён.")
        return
    if url:
        try:
            save_token_from_url(url)
            click.echo("Токен из URL сохранён.")
        except ValueError as e:
            raise SystemExit(str(e)) from e
        return
    if get_token():
        click.echo("Токен уже задан (в конфиге или VK_TOKEN).")
    else:
        from .auth import OAUTH_URL

        click.echo("Токен не задан. Выполните: vk-cli auth")
        click.echo(f"Или откройте вручную: {OAUTH_URL}")


@cli.command("wall")
@click.option(
    "--owner", "-o", type=int, default=0, help="ID владельца стены (0 = текущий пользователь)"
)
@click.option("--count", "-n", type=int, default=10, help="Количество записей (по умолчанию 10)")
@click.option("--offset", type=int, default=0, help="Смещение")
@click.pass_context
def wall(ctx: click.Context, owner: int, count: int, offset: int):
    """Показать записи со стены."""
    api = get_api()
    try:
        if owner:
            r = api.wall.get(owner_id=owner, count=count, offset=offset)
        else:
            r = api.wall.get(count=count, offset=offset)
    except Exception as e:
        raise SystemExit(f"Ошибка API: {e}") from e
    items = r.get("items", [])
    if (ctx.parent and ctx.parent.obj or {}).get("json"):
        _json_output({"count": len(items), "items": items})
        return
    for post in items:
        text = (post.get("text") or "").strip()
        pid = post.get("id")
        click.echo(f"[{pid}] {text[:80]}{'...' if len(text) > 80 else ''}")
        click.echo("---")


@cli.command("post")
@click.option(
    "--owner",
    "-o",
    type=int,
    default=0,
    help="ID владельца (0 = своя стена, для группы отрицательный)",
)
@click.option("--message", "-m", "message", required=True, help="Текст поста")
@click.pass_context
def post(ctx: click.Context, owner: int, message: str):
    """Опубликовать запись на стене."""
    api = get_api()
    try:
        kwargs = {"message": message}
        if owner:
            kwargs["owner_id"] = owner
        pid = api.wall.post(**kwargs)
        if (ctx.parent and ctx.parent.obj or {}).get("json"):
            _json_output({"post_id": pid})
            return
        click.echo(f"Опубликовано, post_id={pid}")
    except Exception as e:
        raise SystemExit(f"Ошибка API: {e}") from e


@cli.command("search")
@click.argument("query", nargs=-1, required=True)
@click.option(
    "--type", "search_type", type=click.Choice(["users", "groups", "wall"]), default="users"
)
@click.option(
    "--owner", "-o", type=int, default=0, help="Wall owner ID (0 = your wall; use negative ID for groups)"
)
@click.option("--count", "-n", type=int, default=20, help="Количество результатов (по умолчанию 20, для wall макс. 100)")
@click.option("--offset", type=int, default=0, help="Смещение для постраничной выдачи")
@click.pass_context
def search(ctx: click.Context, query: tuple, search_type: str, owner: int, count: int, offset: int):
    """Поиск: users, groups или wall."""
    q = " ".join(query)
    api = get_api()
    try:
        if search_type == "users":
            r = api.users.search(q=q, count=min(count, 1000), offset=offset)
            items = r.get("items", [])
            if (ctx.parent and ctx.parent.obj or {}).get("json"):
                _json_output({"type": "users", "count": len(items), "items": items})
                return
            for u in items:
                name = f"{u.get('first_name', '')} {u.get('last_name', '')}".strip()
                click.echo(f"id{u['id']}  {name}")
        elif search_type == "groups":
            r = api.groups.search(q=q, count=min(count, 1000), offset=offset)
            items = r.get("items", [])
            if (ctx.parent and ctx.parent.obj or {}).get("json"):
                _json_output({"type": "groups", "count": len(items), "items": items})
                return
            for g in items:
                click.echo(f"-{g['id']}  {g.get('name', '')}")
        elif search_type == "wall":
            owner_id = owner if owner else api.users.get()[0]["id"]
            r = api.wall.search(
                owner_id=owner_id, query=q, count=min(count, 100), offset=offset
            )
            items = r.get("items", [])
            total = r.get("count", 0)
            if (ctx.parent and ctx.parent.obj or {}).get("json"):
                _json_output(
                    {"type": "wall", "owner_id": owner_id, "total": total, "count": len(items), "items": items}
                )
                return
            if not items and total == 0:
                click.echo("По запросу ничего не найдено на этой стене.")
                return
            if not items:
                click.echo(
                    f"На этой странице записей нет. Всего по запросу найдено: {total} "
                    f"(используйте --offset меньше {total})"
                )
                return
            if total > 0:
                click.echo(f"Всего найдено: {total}. Показаны записи {offset + 1}–{offset + len(items)}:")
            for post in items:
                text = (post.get("text") or "").strip()[:60]
                click.echo(f"[{post.get('id')}] {text}...")
    except Exception as e:
        raise SystemExit(f"Ошибка API: {e}") from e


@cli.command("photos")
@click.option(
    "--owner", "-o", type=int, required=True, help="ID владельца (группа: отрицательный, пользователь: положительный)"
)
@click.option(
    "--album",
    "album_id",
    default="wall",
    help="ID альбома или wall/profile/saved (по умолчанию wall)",
)
@click.option("--count", "-n", type=int, default=20, help="Количество фото (макс. 1000)")
@click.option("--offset", type=int, default=0, help="Смещение")
@click.option("--json", "output_json", is_flag=True, help="Вывод в формате JSON")
@click.pass_context
def photos(
    ctx: click.Context,
    owner: int,
    album_id: str,
    count: int,
    offset: int,
    output_json: bool,
):
    """Список фото с ссылками (стена, альбом группы или пользователя)."""
    api = get_api()
    try:
        kwargs = {
            "owner_id": owner,
            "album_id": album_id,
            "count": min(count, 1000),
            "offset": offset,
            "photo_sizes": 1,
        }
        r = api.photos.get(**kwargs)
    except Exception as e:
        raise SystemExit(f"Ошибка API: {e}") from e
    items = r.get("items", [])
    if output_json or (ctx.parent and ctx.parent.obj or {}).get("json"):
        out = [{"id": p.get("id"), "url": _best_photo_url(p)} for p in items]
        _json_output({"count": len(out), "items": out})
        return
    for photo in items:
        url = _best_photo_url(photo)
        if url:
            click.echo(url)
        else:
            click.echo(f"[id{photo.get('id')}] (no url)", err=True)
    if not items:
        click.echo("Фото не найдено.")

@cli.command("me")
@click.pass_context
def me(ctx: click.Context):
    """Показать текущего пользователя (профиль)."""
    api = get_api()
    try:
        users = api.users.get(fields="photo_50,status")
        if not users:
            raise SystemExit("Не удалось получить профиль.")
        u = users[0]
        if (ctx.parent and ctx.parent.obj or {}).get("json"):
            _json_output(u)
            return
        name = f"{u.get('first_name', '')} {u.get('last_name', '')}".strip()
        click.echo(f"id: {u['id']}")
        click.echo(f"Имя: {name}")
        if u.get("status"):
            click.echo(f"Статус: {u['status']}")
    except Exception as e:
        raise SystemExit(f"Ошибка API: {e}") from e


def main():
    cli()


if __name__ == "__main__":
    main()
