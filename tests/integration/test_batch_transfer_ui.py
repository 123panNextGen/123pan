import os
from unittest.mock import MagicMock

import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication
from qfluentwidgets import PushButton

from src.app.common.i18n import tr
from src.app.common.transfer_store import STATUS_PAUSED
from src.app.view.transfer_interface import TransferInterface


@pytest.mark.parametrize("kind", ["download", "upload"])
def test_batch_selection_and_queue(tmp_db, tmp_path, kind):
    app = QApplication.instance() or QApplication([])
    view = TransferInterface()
    view.set_pan(MagicMock())
    view.update_concurrent_limits(max_uploads=0, max_downloads=0)
    table = getattr(view, kind + "Table")
    frame = getattr(view, kind + "Frame")
    tasks = getattr(view, kind + "_tasks")
    queue = getattr(view, "_pending_" + kind + "_queue")
    for number in range(3):
        path = str(tmp_path / str(number))
        if kind == "upload":
            view.add_upload_task(str(number), 10, path, 0)
        else:
            view.add_download_task(str(number), 10, number, path)
    first, untouched, last = tasks
    buttons = {b.text(): b for b in frame.findChildren(PushButton)}
    pause = buttons[tr("transfer.batch_pause", "批量暂停")]
    start = buttons[tr("transfer.batch_start", "批量开始")]
    delete = buttons[tr("transfer.batch_delete", "批量删除")]
    assert not pause.isEnabled()
    view.resize(950, 550)
    view.show()
    view.segmentedWidget.setCurrentItem(kind)
    view._TransferInterface__onSegmentChanged(kind)
    app.processEvents()
    for row in (0, 2):
        pos = table.visualItemRect(table.item(row, 0)).center()
        QTest.mouseClick(table.viewport(), Qt.MouseButton.LeftButton, pos=pos)
    pause.click()
    assert queue == [untouched]
    assert first.status == last.status == STATUS_PAUSED
    start.click()
    assert queue == [untouched, first, last]
    delete.click()
    assert tasks == queue == [untouched]
    assert table.item(0, 0).text() == untouched.file_name
    assert not delete.isEnabled()
    buttons[tr("transfer.select_all", "全选")].click()
    delete.click()
    assert not tasks and not queue
    view.close()
