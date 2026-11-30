import os
import time
from threading import Event
from unittest.mock import MagicMock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtCore import QEventLoop
from PySide6.QtWidgets import QApplication

from src.app.common.i18n import tr
from src.app.view.transfer_interface import TransferInterface


def test_failure_retry_and_queue_promotion(tmp_db, tmp_path):
    app = QApplication.instance() or QApplication([])
    view = TransferInterface()
    pan = MagicMock()
    pan.get_dir_by_id.return_value = (0, [])
    pan.link_by_fileDetail.return_value = "mock://download"
    release = [Event() for _ in range(3)]
    calls = []

    def download(url, path, size, *, progress_callback, **kwargs):
        attempt = len(calls)
        calls.append(path.name)
        progress_callback(0, size)
        path.with_suffix(".tmp").write_bytes(b"x" * 50)
        progress_callback(50, size)
        assert release[attempt].wait(5)
        if attempt == 0:
            return False
        path.write_bytes(b"x" * size)
        return True

    def until(predicate):
        deadline = time.monotonic() + 5
        while not predicate():
            assert time.monotonic() < deadline
            app.processEvents(QEventLoop.ProcessEventsFlag.AllEvents, 10)
            time.sleep(0.005)

    pan.download_file.side_effect = download
    view.set_pan(pan)
    view.update_concurrent_limits(max_downloads=1)

    def status(row):
        return view.downloadTable.item(row, 6).text()

    downloading = tr("transfer.status_downloading", "下载中")
    queued = tr("transfer.status_queued", "排队中")
    try:
        first = view.add_download_task("a", 100, 1, str(tmp_path / "a"))
        second = view.add_download_task("b", 100, 2, str(tmp_path / "b"))
        assert (status(0), status(1)) == (downloading, queued)
        until(lambda: first.speed > 0)
        release[0].set()
        until(lambda: second.progress == 50)
        assert status(0) == tr("transfer.status_failed", "失败")
        assert first.speed == 0
        assert status(1) == downloading

        view._retry_task(first, "download")
        assert status(0) == queued
        assert view.downloadTable.item(0, 3).text() == "--"
        view._TransferInterface__update_total_speed()
        assert view.downloadTotalSpeedLabel.text().endswith(view.downloadTable.item(1, 3).text())

        release[1].set()
        until(lambda: first.progress == 50)
        assert status(0) == tr("transfer.status_resuming", "续传中")
        release[2].set()
        until(lambda: not view.download_threads)
        assert calls == ["a", "b", "a"]
        assert all(status(row) == tr("transfer.status_completed", "已完成") for row in (0, 1))
        view._TransferInterface__update_total_speed()
        assert view.downloadTotalSpeedLabel.text().endswith("--")
    finally:
        for event in release:
            event.set()
        view.shutdown()
        view.close()
