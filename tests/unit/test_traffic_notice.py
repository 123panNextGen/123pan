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
from PySide6.QtWidgets import QApplication

from src.app.common.traffic_notice import (
    TRAFFIC_LIMIT_NOTICE_CONTENT,
    TRAFFIC_LIMIT_NOTICE_URL,
    is_traffic_related_error,
)
from src.app.view.traffic_notice import TrafficLimitNoticeDialog


@pytest.fixture(scope="module")
def qapp():
    return QApplication.instance() or QApplication([])


def test_traffic_error_codes():
    assert is_traffic_related_error("获取下载链接失败，返回码: 5113")
    assert is_traffic_related_error("{'code': 5114, 'message': 'limit'}")


def test_traffic_error_keywords():
    assert is_traffic_related_error("上传失败：下载流量不足")
    assert is_traffic_related_error("traffic limit exceeded")
    assert not is_traffic_related_error("网络连接超时")
    assert not is_traffic_related_error("")


def test_notice_dialog_contains_url_and_content(qapp):
    dialog = TrafficLimitNoticeDialog(detail="返回码 5113")
    try:
        text = dialog.browser.toPlainText()
        assert TRAFFIC_LIMIT_NOTICE_URL in text
        assert "免费用户" in text
        assert "返回码 5113" in text
        assert len(TRAFFIC_LIMIT_NOTICE_CONTENT) > 100
    finally:
        dialog.deleteLater()


def test_transfer_error_shows_notice_once(qapp, tmp_db, monkeypatch):
    import src.app.view.transfer_interface as ti_mod

    calls = []
    monkeypatch.setattr(
        ti_mod,
        "show_traffic_limit_notice",
        lambda parent=None, detail="": calls.append(detail),
    )

    view = ti_mod.TransferInterface()
    try:
        view._TransferInterface__show_traffic_notice_if_needed(
            "下载失败：流量不足 (5113)"
        )
        view._TransferInterface__show_traffic_notice_if_needed(
            "下载失败：流量不足 (5113)"
        )
        assert len(calls) == 1
        assert calls[0] == "下载失败：流量不足 (5113)"
    finally:
        view.close()
