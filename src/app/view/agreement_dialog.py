"""
Copyright (C) 2026 123panNextGen
[https://github.com/123panNextGen/123pan]

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.
"""

from pathlib import Path

from PySide6.QtWidgets import QDialog, QHBoxLayout, QVBoxLayout

from qfluentwidgets import (
    BodyLabel,
    CheckBox,
    PrimaryPushButton,
    PushButton,
    TextBrowser,
    TitleLabel,
)

from ..common.i18n import tr
from ..common.log import get_logger

logger = get_logger(__name__)

# 协议文本目录（按语言区分的 Markdown 文件）
_AGREEMENT_DIR = Path(__file__).resolve().parent.parent / "resource" / "agreement"

# 当前协议版本。协议内容发生实质性变更时递增，
# 已同意旧版本的用户会在下次启动时重新看到协议对话框。
AGREEMENT_VERSION = 1


def load_agreement_text(lang_code="zh_CN"):
    """读取指定语言的协议正文（Markdown）。

    文件缺失或读取失败时回退到 zh_CN，再失败则返回空字符串。
    """
    for code in (lang_code, "zh_CN"):
        file_path = _AGREEMENT_DIR / f"user_agreement_{code}.md"
        try:
            return file_path.read_text(encoding="utf-8")
        except OSError as e:
            logger.warning("读取用户协议失败: %s (%s)", file_path, e)
    return ""


class AgreementDialog(QDialog):
    """用户协议与许可证同意对话框。

    必须先勾选“我已阅读并同意”才能继续；
    点击“不同意并退出”等价于 reject，调用方应结束程序。
    """

    def __init__(self, lang_code="zh_CN", parent=None):
        super().__init__(parent)
        self.setWindowTitle(tr("agreement.title", "用户协议与许可"))
        # 最小尺寸 + 可拉伸，兼容高 DPI 与不同平台的字体缩放
        self.setMinimumSize(560, 480)
        self.resize(680, 620)
        logger.debug("AgreementDialog 初始化")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(12)

        title = TitleLabel(tr("agreement.title", "用户协议与许可"))
        layout.addWidget(title)

        hint = BodyLabel(
            tr(
                "agreement.hint",
                "请阅读以下用户协议与开源许可声明。勾选同意后方可继续使用。",
            )
        )
        hint.setWordWrap(True)
        layout.addWidget(hint)

        self.text_browser = TextBrowser(self)
        self.text_browser.setObjectName("agreementBrowser")
        self.text_browser.setMarkdown(load_agreement_text(lang_code))
        layout.addWidget(self.text_browser, 1)

        self.checkbox = CheckBox(
            tr("agreement.checkbox", "我已阅读并同意上述用户协议与开源许可声明")
        )
        self.checkbox.setChecked(False)
        self.checkbox.stateChanged.connect(self.__onCheckboxChanged)
        layout.addWidget(self.checkbox)

        buttons = QHBoxLayout()
        buttons.addStretch()
        self.btn_decline = PushButton(tr("agreement.decline", "不同意并退出"))
        self.btn_agree = PrimaryPushButton(tr("agreement.agree", "同意并继续"))
        self.btn_agree.setEnabled(False)
        self.btn_decline.clicked.connect(self.reject)
        self.btn_agree.clicked.connect(self.accept)
        buttons.addWidget(self.btn_decline)
        buttons.addWidget(self.btn_agree)
        layout.addLayout(buttons)

    def __onCheckboxChanged(self):
        """勾选状态决定“同意并继续”是否可用。"""
        self.btn_agree.setEnabled(self.checkbox.isChecked())

    def is_agreed(self):
        """是否已勾选同意。"""
        return self.checkbox.isChecked()
