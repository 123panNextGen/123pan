"""
Copyright (C) 2026 123panNextGen
[https://github.com/123panNextGen/123pan]

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.
"""

import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from unittest.mock import MagicMock
from PySide6.QtWidgets import QApplication

from src.app.view.main_window import MainWindow
from src.app.view.transfer_interface import TransferInterface


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def test_reset_for_account_clears_active_and_queued_tasks(qapp, tmp_db, tmp_path):
    view = TransferInterface()
    try:
        view.add_download_task("a.bin", 10, 1, str(tmp_path / "a.bin"))
        view._pending_download_queue.append(view.download_tasks[0])

        assert view._store.get_active_tasks()

        view.reset_for_account()

        assert view.download_tasks == []
        assert view._pending_download_queue == []
        assert view._active_download_count == 0
        assert view._store.get_active_tasks() == []
    finally:
        view.close()


def test_release_old_pan_closes_session_and_resets_transfer(qapp):
    transfer = MagicMock()
    old_pan = MagicMock()
    window = MainWindow.__new__(MainWindow)
    window._lazy_built = {"TransferInterface": transfer}

    window._release_old_pan(old_pan)

    transfer.reset_for_account.assert_called_once()
    old_pan.close.assert_called_once()


def test_release_old_pan_ignores_none(qapp):
    window = MainWindow.__new__(MainWindow)
    window._lazy_built = {}
    # 不应抛异常
    window._release_old_pan(None)
