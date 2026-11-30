"""The ``history`` commands (their docstrings are the CLI help, keep them Vietnamese)."""

from __future__ import annotations

import sqlite3
from typing import Annotated

import typer
from rich.markup import escape
from rich.table import Table

from ..history import History
from ..platform_utils import open_folder
from .console import console, err_console


history_app = typer.Typer(help="Xem và quản lý lịch sử tải.", no_args_is_help=True)


def open_history() -> History | None:
    try:
        return History()
    except (OSError, sqlite3.Error) as exc:
        err_console.print(f"[yellow]Không mở được lịch sử ({escape(str(exc))}); tiếp tục mà không ghi lịch sử.[/]")
        return None


def _require_history() -> History:
    hist = open_history()
    if hist is None:
        raise typer.Exit(1)
    return hist


@history_app.command("list")
def history_list(
    limit: Annotated[int, typer.Option("--limit", "-n", min=1, help="Số mục tối đa.")] = 20,
    search: Annotated[
        str | None, typer.Option("--search", "-s", help="Tìm theo tiêu đề hoặc URL.")
    ] = None,
) -> None:
    """Liệt kê các lần tải gần nhất."""
    records = _require_history().list(limit=limit, search=search)
    if not records:
        console.print("[yellow]Lịch sử trống.[/]" if not search else "[yellow]Không có kết quả.[/]")
        return
    table = Table("ID", "Thời gian", "Loại", "Tiêu đề", "File")
    for r in records:
        table.add_row(
            str(r.id),
            r.downloaded_at.replace("T", " "),
            r.kind,
            escape(r.title or "?"),
            escape(r.filepath or ""),
        )
    console.print(table)


@history_app.command("remove")
def history_remove(
    record_id: Annotated[int, typer.Argument(help="ID trong lịch sử (xem bằng `history list`).")],
) -> None:
    """Xóa một mục khỏi lịch sử (không xóa file đã tải)."""
    if _require_history().remove(record_id):
        console.print(f"[green]Đã xóa mục {record_id} khỏi lịch sử.[/]")
    else:
        err_console.print(f"[red]Không có mục {record_id}.[/]")
        raise typer.Exit(1)


@history_app.command("clear")
def history_clear(
    yes: Annotated[bool, typer.Option("--yes", "-y", help="Không hỏi xác nhận.")] = False,
) -> None:
    """Xóa toàn bộ lịch sử (không xóa file đã tải)."""
    if not yes and not typer.confirm("Xóa toàn bộ lịch sử tải?"):
        raise typer.Abort()
    count = _require_history().clear()
    console.print(f"[green]Đã xóa {count} mục.[/]")


@history_app.command("open")
def history_open(
    record_id: Annotated[int, typer.Argument(help="ID trong lịch sử.")],
) -> None:
    """Mở thư mục chứa file đã tải."""
    record = _require_history().get_by_id(record_id)
    if record is None or not record.filepath:
        err_console.print(f"[red]Không có mục {record_id} hoặc mục này không có đường dẫn file.[/]")
        raise typer.Exit(1)
    try:
        open_folder(record.filepath)
    except FileNotFoundError as exc:
        err_console.print(f"[red]{escape(str(exc))}[/]")
        raise typer.Exit(1) from None
