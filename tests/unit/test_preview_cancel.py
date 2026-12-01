"""
Copyright (C) 2026 123panNextGen
[https://github.com/123panNextGen/123pan]

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.
"""

import os
from pathlib import Path
from threading import Event
from unittest.mock import MagicMock

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtWidgets import QApplication

from src.app.preview.preview_dialog import _DownloadPreviewThread


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def test_cancel_before_start_emits_cancelled(qapp):
    thread = _DownloadPreviewThread(MagicMock(), {"FileName": "a.txt"})
    results = []
    thread.finished.connect(lambda path, error: results.append((path, error)))

    thread.cancel()
    thread.run()

    assert results == [("", "已取消")]


def test_cancel_during_download_cleans_temp_dir(qapp):
    pan = MagicMock()
    pan.link_by_fileDetail.return_value = "https://cdn.example.com/file"
    started = Event()

    def _download(_url, path, _size, *, cancel_event=None, **_kwargs):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(b"partial")
        started.set()
        # 取消事件由预览对话框/线程关闭时触发
        assert cancel_event.wait(3)
        return False

    pan.download_file.side_effect = _download
    thread = _DownloadPreviewThread(
        pan, {"FileName": "a.bin", "Size": 10}
    )
    results = []
    thread.finished.connect(lambda path, error: results.append((path, error)))

    thread.start()
    assert started.wait(3)
    temp_dir = Path(thread.tmp_dir)
    assert temp_dir.exists()

    thread.cancel()
    assert thread.wait(5000)
    for _ in range(10):
        qapp.processEvents()
    assert not temp_dir.exists()
    assert results == [("", "已取消")]
