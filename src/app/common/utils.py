"""
Copyright (C) 2026 123panNextGen
[https://github.com/123panNextGen/123pan]

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.
"""

import re
from urllib.parse import urlparse

from PySide6.QtCore import QEvent, QObject
from PySide6.QtWidgets import QHeaderView

# 跨平台文件名中的非法/控制字符（Windows 限制最严格，统一按此处理）
_INVALID_FILENAME_CHARS = re.compile(r"[\x00-\x1f\x7f<>:\"|?*]")

# Windows 保留设备名（不区分大小写，带扩展名同样保留）
_WINDOWS_RESERVED_NAMES = frozenset(
    {"CON", "PRN", "AUX", "NUL"}
    | {f"COM{i}" for i in range(1, 10)}
    | {f"LPT{i}" for i in range(1, 10)}
)


def format_file_size(size):
    """将字节数格式化为人类可读的文件大小字符串。

    Args:
        size: 文件大小（字节）

    Returns:
        格式化后的字符串，如 "1.5 GB"、"256 KB"
    """
    if size < 0:
        return "0 B"
    if size == 0:
        return "0 B"

    units = ["B", "KB", "MB", "GB", "TB", "PB"]
    unit_index = 0
    value = float(size)
    while value >= 1024.0 and unit_index < len(units) - 1:
        value /= 1024.0
        unit_index += 1

    # B 级别显示整数，其他级别保留一位小数（兼容旧版行为）
    rounded = round(value, 2)
    if unit_index == 0:
        return f"{int(rounded)} {units[unit_index]}"
    return f"{rounded} {units[unit_index]}"


def safe_filename(name, fallback="download"):
    """把服务端返回的文件名转换为可安全用于本地路径的文件名。

    仅取最后一段路径并替换非法字符，避免形如 ``../../evil`` 的文件名
    在拼接保存目录时越出目标目录（路径穿越），也避免 Windows 上的
    非法字符导致保存失败。

    Args:
        name: 原始文件名（可能含路径分隔符或非法字符）。
        fallback: 清洗后为空时使用的备用名称。

    Returns:
        可安全拼接的文件名。
    """
    raw = str(name or "")
    # 同时处理 Windows 反斜杠与 POSIX 斜杠分隔符
    raw = raw.replace("\\", "/").rsplit("/", 1)[-1]
    raw = _INVALID_FILENAME_CHARS.sub("_", raw).strip().rstrip(". ")
    if not raw or raw in {".", ".."}:
        return fallback
    # 保留设备名即使带扩展名也无法在 Windows 上创建
    if raw.split(".", 1)[0].upper() in _WINDOWS_RESERVED_NAMES:
        raw = "_" + raw
    # 大部分文件系统单个文件名上限 255 字节，留出扩展名/后缀余量
    return raw[:200]


def redact_url(url):
    """只保留 URL 的协议与主机，用于日志中隐藏签名/token 等敏感参数。"""
    try:
        parsed = urlparse(str(url or ""))
    except ValueError:
        return "<invalid-url>"
    if not parsed.netloc:
        return "<invalid-url>"
    return f"{parsed.scheme}://{parsed.netloc}/..."


def format_speed(bps):
    """将字节/秒格式化为可读速度字符串。

    Args:
        bps: 每秒传输字节数（<=0 时显示占位符 "--"）

    Returns:
        格式化后的速度字符串，如 "1.5 MB/s"、"256 KB/s"、"--"
    """
    if bps <= 0:
        return "--"
    return format_file_size(bps) + "/s"


def configure_resizable_header(table, stretch_column=0, default_widths=None):
    """配置表格表头：所有列可交互调整列宽，指定列吸收多余宽度。

    所有列默认可拖动调整宽度；表格变宽（窗口 resize）时，
    stretch_column 自动吸收多余宽度，避免右侧出现空白。
    使用该工具后无需再手动 setSectionResizeMode。

    Args:
        table: 表格控件（QTableWidget / qfluentwidgets.TableWidget）
        stretch_column: 吸收多余宽度的列号（默认 0）
        default_widths: {列号: 初始宽度}，设置部分列的初始宽度

    Returns:
        callable: stretch() 函数，可在界面 resize 时主动调用
        （内部已自动监听表格 resize，通常无需手动调用）
    """
    header = table.horizontalHeader()
    if header is None:
        return lambda: None

    header.setSectionResizeMode(QHeaderView.ResizeMode.Interactive)
    header.setMinimumSectionSize(40)
    if default_widths:
        for col, width in default_widths.items():
            try:
                header.resizeSection(int(col), int(width))
            except (TypeError, ValueError):
                pass

    def _stretch():
        try:
            if header is None or header.count() == 0:
                return
            total = sum(header.sectionSize(i) for i in range(header.count()))
            extra = header.viewport().width() - total
            if extra > 10:
                header.resizeSection(
                    stretch_column, header.sectionSize(stretch_column) + extra
                )
        except RuntimeError:
            # 表格销毁过程中 header 已被删除
            pass

    class _StretchFilter(QObject):
        def eventFilter(self, _obj, event):
            if event.type() == QEvent.Type.Resize:
                _stretch()
            return False

    table.installEventFilter(_StretchFilter(table))
    _stretch()
    return _stretch
