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

from src.app.common.i18n import tr
from src.app.common.transfer_store import (
    STATUS_COMPLETED,
    STATUS_DOWNLOADING,
    STATUS_FAILED,
    STATUS_PAUSED,
    STATUS_QUEUED,
    STATUS_RESUMING,
    STATUS_UPLOADING,
    STATUS_VALIDATING,
    STATUS_WAITING,
)
from src.app.view.transfer_table import transfer_status_text


def test_status_codes_have_stable_text():
    assert transfer_status_text(STATUS_WAITING) == tr(
        "transfer.status_waiting", "等待中"
    )
    assert transfer_status_text(STATUS_QUEUED) == tr(
        "transfer.status_queued", "排队中"
    )
    assert transfer_status_text(STATUS_PAUSED) == tr(
        "transfer.status_paused", "已暂停"
    )
    assert transfer_status_text(STATUS_UPLOADING) == tr(
        "transfer.status_uploading", "上传中"
    )
    assert transfer_status_text(STATUS_DOWNLOADING) == tr(
        "transfer.status_downloading", "下载中"
    )
    assert transfer_status_text(STATUS_RESUMING) == tr(
        "transfer.status_resuming", "续传中"
    )
    assert transfer_status_text(STATUS_COMPLETED) == tr(
        "transfer.status_completed", "已完成"
    )
    assert transfer_status_text(STATUS_FAILED) == tr(
        "transfer.status_failed", "失败"
    )


def test_validating_status_includes_percent():
    assert transfer_status_text(STATUS_VALIDATING, 42).endswith("42%")


def test_unknown_legacy_status_passthrough():
    """旧历史记录中保存的中文状态字符串应原样显示。"""
    assert transfer_status_text("已暂停") == "已暂停"
