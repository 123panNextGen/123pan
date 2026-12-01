"""
Copyright (C) 2026 123panNextGen
[https://github.com/123panNextGen/123pan]

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.
"""

import html

from PySide6.QtCore import QUrl
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QDialog,
    QHBoxLayout,
    QTextBrowser,
    QVBoxLayout,
)

from qfluentwidgets import PrimaryPushButton, PushButton, SubtitleLabel

from ..common.i18n import tr
from ..common.traffic_notice import (
    TRAFFIC_LIMIT_NOTICE_CONTENT,
    TRAFFIC_LIMIT_NOTICE_TITLE,
    TRAFFIC_LIMIT_NOTICE_URL,
)


class TrafficLimitNoticeDialog(QDialog):
    """展示流量限制公告（URL + 公告内容）。"""

    def __init__(self, detail="", parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("traffic_notice.window_title", "流量限制说明"))
        self.resize(640, 560)
        self.setMinimumSize(480, 400)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 18, 20, 18)
        layout.setSpacing(12)

        title = SubtitleLabel(TRAFFIC_LIMIT_NOTICE_TITLE, self)
        layout.addWidget(title)

        self.browser = QTextBrowser(self)
        self.browser.setOpenExternalLinks(True)
        self.browser.setHtml(self._build_html(detail))
        layout.addWidget(self.browser, 1)

        button_row = QHBoxLayout()
        button_row.addStretch()
        open_button = PrimaryPushButton(
            tr("traffic_notice.open", "打开公告页面"), self
        )
        open_button.clicked.connect(self._open_notice)
        close_button = PushButton(tr("traffic_notice.close", "关闭"), self)
        close_button.clicked.connect(self.accept)
        button_row.addWidget(open_button)
        button_row.addWidget(close_button)
        layout.addLayout(button_row)

    @staticmethod
    def _build_html(detail):
        url = html.escape(TRAFFIC_LIMIT_NOTICE_URL, quote=True)
        content = html.escape(TRAFFIC_LIMIT_NOTICE_CONTENT).replace("\n", "<br>")
        detail_html = ""
        if detail:
            detail_text = html.escape(str(detail)).replace("\n", "<br>")
            detail_html = (
                "<p style='color:#c0392b'>"
                + html.escape(tr("traffic_notice.reason", "失败原因："))
                + detail_text
                + "</p>"
            )
        return (
            detail_html
            + "<p>"
            + html.escape(tr("traffic_notice.url_label", "公告地址："))
            + f"<a href=\"{url}\">{url}</a>"
            + "</p><hr>"
            + "<p style='line-height:1.6'>"
            + content
            + "</p>"
        )

    def _open_notice(self):
        QDesktopServices.openUrl(QUrl(TRAFFIC_LIMIT_NOTICE_URL))


def show_traffic_limit_notice(parent=None, detail=""):
    """弹出流量限制公告，返回用户是否确认阅读。"""
    dialog = TrafficLimitNoticeDialog(detail=detail, parent=parent)
    dialog.exec()
