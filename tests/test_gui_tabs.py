"""Queue and history tab tests: real widgets, but no download threads and no real dialogs."""

from __future__ import annotations

from pathlib import Path

import pytest

from youtube_vault.download_queue import DownloadItem, ItemStatus


class FakeQueue:
    """Stands in for DownloadQueue; records the calls made by the buttons."""

    max_workers = 2
    max_retries = 3

    def __init__(self, items: list[DownloadItem]) -> None:
        self._items = {i.id: i for i in items}
        self.calls: list[tuple[str, int]] = []

    def get(self, item_id: int) -> DownloadItem | None:
        return self._items.get(item_id)

    def items(self) -> list[DownloadItem]:
        return list(self._items.values())

    def forget(self, item_id: int) -> None:
        del self._items[item_id]

    def pause(self, item_id: int) -> None:
        self.calls.append(("pause", item_id))

    def resume(self, item_id: int) -> None:
        self.calls.append(("resume", item_id))

    def retry(self, item_id: int) -> None:
        self.calls.append(("retry", item_id))

    def cancel(self, item_id: int) -> None:
        self.calls.append(("cancel", item_id))

    def set_max_workers(self, n: int) -> None:
        self.calls.append(("workers", n))


@pytest.fixture
def opened(monkeypatch) -> list:
    from youtube_vault.gui import widgets

    paths: list = []
    monkeypatch.setattr(widgets, "open_folder", paths.append)
    return paths


# -------------------------------- queue tab -------------------------------- #
@pytest.fixture
def make_queue_tab(tk_root, tmp_path):
    from youtube_vault.gui.queue_tab import QueueTab

    def factory(*statuses: ItemStatus):
        """One item per status, with ids 1, 2, 3…"""
        items = [
            DownloadItem(id=n, url=f"https://youtu.be/{n}", output_dir=tmp_path, status=status)
            for n, status in enumerate(statuses, start=1)
        ]
        queue = FakeQueue(items)
        tab = QueueTab(tk_root, queue=queue)
        for item in items:
            tab.render_item(item)
        return tab, queue, items

    return factory


def test_queue_pause_and_cancel_only_selected(make_queue_tab):
    tab, queue, _ = make_queue_tab(*[ItemStatus.DOWNLOADING] * 3)
    tab.tree.selection_set("1", "3")
    tab.pause_selected()
    tab.cancel_selected()
    assert queue.calls == [("pause", 1), ("pause", 3), ("cancel", 1), ("cancel", 3)]


def test_queue_resume_only_paused_and_retry_only_failed_or_cancelled(make_queue_tab):
    tab, queue, _ = make_queue_tab(
        ItemStatus.PAUSED, ItemStatus.FAILED, ItemStatus.CANCELLED,
        ItemStatus.COMPLETED, ItemStatus.DOWNLOADING,
    )
    tab.tree.selection_set("1", "2", "3", "4", "5")
    tab.resume_selected()
    assert queue.calls == [("resume", 1)]
    queue.calls.clear()
    tab.retry_selected()
    assert queue.calls == [("retry", 2), ("retry", 3)]


def test_queue_buttons_without_selection_do_nothing(make_queue_tab, opened):
    tab, queue, _ = make_queue_tab(ItemStatus.DOWNLOADING)
    tab.pause_selected()
    tab.cancel_selected()
    tab.open_selected_folder()
    assert queue.calls == []
    assert opened == []


def test_queue_ignores_rows_no_longer_in_the_queue(make_queue_tab):
    tab, queue, _ = make_queue_tab(ItemStatus.DOWNLOADING)
    tab.tree.selection_set("1")
    queue.forget(1)
    tab.cancel_selected()
    assert queue.calls == []


def test_queue_worker_count_is_applied(make_queue_tab):
    tab, queue, _ = make_queue_tab()
    assert tab.workers_var.get() == 2
    tab.workers_var.set(4)
    tab._on_workers_change()
    assert queue.calls == [("workers", 4)]


@pytest.mark.parametrize(("status", "tag"), [
    (ItemStatus.FAILED, "failed"),
    (ItemStatus.COMPLETED, "completed"),
    (ItemStatus.SKIPPED, "muted"),
    (ItemStatus.CANCELLED, "muted"),
    (ItemStatus.PAUSED, "muted"),
])
def test_queue_row_tag_follows_status(make_queue_tab, status, tag):
    tab, _, items = make_queue_tab(ItemStatus.DOWNLOADING)
    assert not tab.tree.item("1", "tags")
    items[0].status = status
    tab.render_item(items[0])
    assert tuple(tab.tree.item("1", "tags")) == (tag,)
    assert tab.tree.get_children() == ("1",)  # updated in place, not added again


def test_queue_detail_shows_error_and_files(make_queue_tab, tmp_path):
    tab, _, items = make_queue_tab(ItemStatus.FAILED)
    final = tmp_path / "Clip.mp4"
    items[0].error = "Video unavailable"
    items[0].files = [final]
    tab.tree.selection_set("1")
    tab.update_detail()
    assert tab.detail_var.get().split("\n") == [
        "https://youtu.be/1", "Lỗi: Video unavailable", f"File: {final}"]

    tab.tree.selection_set()
    tab.update_detail()
    assert tab.detail_var.get() == ""


def test_queue_opens_file_or_output_folder(make_queue_tab, opened, tmp_path):
    tab, _, items = make_queue_tab(ItemStatus.DOWNLOADING)
    tab.tree.selection_set("1")
    tab.open_selected_folder()
    items[0].files = [tmp_path / "Clip.mp4"]
    tab.open_selected_folder()
    assert opened == [tmp_path, tmp_path / "Clip.mp4"]


# ------------------------------- history tab ------------------------------- #
@pytest.fixture
def history_tab(tk_root, history):
    from youtube_vault.gui.history_tab import HistoryTab

    for name in ("a", "b", "c"):
        history.add(f"youtube {name}", "video", title=name, filepath=f"C:/x/{name}.mp4")
    tab = HistoryTab(tk_root, history=history)
    tab.refresh()
    return tab


def _ids_by_title(history) -> dict[str, str]:
    return {r.title: str(r.id) for r in history.list()}


def _answer(monkeypatch, value: bool) -> list[str]:
    asked: list[str] = []
    monkeypatch.setattr(
        "tkinter.messagebox.askyesno", lambda title, msg, **kw: asked.append(msg) or value)
    return asked


def test_history_declining_keeps_entries(history_tab, history, monkeypatch):
    asked = _answer(monkeypatch, False)
    history_tab.tree.selection_set(_ids_by_title(history)["a"])
    history_tab.remove_selected()
    assert "Xóa 1 mục" in asked[0]
    assert set(_ids_by_title(history)) == {"a", "b", "c"}
    assert len(history_tab.tree.get_children()) == 3


def test_history_accepting_removes_only_selected(history_tab, history, monkeypatch):
    asked = _answer(monkeypatch, True)
    ids = _ids_by_title(history)
    history_tab.tree.selection_set(ids["a"], ids["c"])
    history_tab.remove_selected()
    assert "Xóa 2 mục" in asked[0]
    assert set(_ids_by_title(history)) == {"b"}
    assert history_tab.tree.get_children() == (ids["b"],)
    assert history_tab.info_var.get() == "1 mục"


def test_history_opens_selected_file(history_tab, history, opened):
    history_tab.tree.selection_set(_ids_by_title(history)["b"])
    history_tab.open_selected_folder()
    assert opened == ["C:/x/b.mp4"]


def test_history_open_ignores_entry_removed_elsewhere(history_tab, history, opened):
    record_id = _ids_by_title(history)["b"]
    history_tab.tree.selection_set(record_id)
    history.remove(int(record_id))
    history_tab.open_selected_folder()
    assert opened == []


def test_history_without_selection_does_nothing(history_tab, history, monkeypatch, opened):
    asked = _answer(monkeypatch, True)
    history_tab.remove_selected()
    history_tab.open_selected_folder()
    assert asked == [] and opened == []
    assert len(history.list()) == 3


def test_history_unavailable_shows_message(tk_root):
    from youtube_vault.gui.history_tab import HistoryTab

    tab = HistoryTab(tk_root, history=None)
    tab.refresh()
    assert tab.info_var.get() == "Không mở được file lịch sử."
    assert tab.tree.get_children() == ()


# --------------------------------- widgets --------------------------------- #
def test_open_path_error_shows_dialog(tk_root, monkeypatch, tmp_path):
    from youtube_vault.gui.widgets import open_path

    errors: list[str] = []
    monkeypatch.setattr("tkinter.messagebox.showerror", lambda title, msg, **kw: errors.append(msg))
    missing = Path(tmp_path) / "gone" / "clip.mp4"
    open_path(tk_root, missing)
    assert len(errors) == 1
    assert str(missing.parent) in errors[0]
