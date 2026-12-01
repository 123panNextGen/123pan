"""
Copyright (C) 2026 123panNextGen
[https://github.com/123panNextGen/123pan]

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.
"""

from datetime import datetime

from PySide6.QtCore import QAbstractTableModel, QModelIndex, Qt

from qfluentwidgets import FluentIcon as FIF

from ..common.i18n import tr
from ..common.utils import format_file_size
from .icons import icon


_FILE_ICON_GROUPS = (
    (("png", "jpg", "jpeg", "webp", "gif", "bmp", "svg", "ico", "tiff", "tif", "heic", "heif"), FIF.PHOTO),
    (("mp4", "mkv", "webm", "avi", "mov", "flv", "wmv", "m4v", "3gp"), FIF.VIDEO),
    (("mp3", "wav", "flac", "ogg", "aac", "wma", "m4a", "opus", "ape"), FIF.MUSIC),
    (("py", "json", "xml", "sh", "bat", "ps1", "sql", "html", "css", "js", "ts", "c", "cpp", "h", "hpp", "java", "kt", "rs", "go", "rb", "php", "lua", "r", "swift", "scala"), FIF.CODE),
    (("zip", "rar", "7z", "tar", "gz", "bz2", "xz"), FIF.ZIP_FOLDER),
    (("ppt", "pptx", "odp"), FIF.PROJECTOR),
    (("xls", "xlsx", "ods", "csv"), FIF.PIE_SINGLE),
    (("ttf", "otf", "woff", "woff2"), FIF.FONT),
)
_FILE_ICON_MAP = {
    extension: fluent_icon
    for extensions, fluent_icon in _FILE_ICON_GROUPS
    for extension in extensions
}


def _file_icon(file_name):
    """根据文件后缀返回 FluentIcon，未知类型使用通用文档图标。"""
    extension = file_name.rsplit(".", 1)[-1].lower() if "." in file_name else ""
    return icon(_FILE_ICON_MAP.get(extension, FIF.DOCUMENT))


def _as_int(value, default=0):
    """安全转换为整数，非法值回退到默认值。"""
    try:
        return int(value or 0)
    except (TypeError, ValueError):
        return default


def format_date_text(ts):
    """将时间戳格式化为 'YYYY-MM-DD HH:MM'，非法值返回空串。"""
    if not ts:
        return ""
    try:
        return datetime.fromtimestamp(int(ts)).strftime("%Y-%m-%d %H:%M")
    except (ValueError, OSError):
        return ""


class FileTableModel(QAbstractTableModel):
    """文件列表数据模型（QTableView 使用，避免逐行创建 QTableWidgetItem）。"""

    COL_NAME = 0
    COL_TYPE = 1
    COL_SIZE = 2
    COL_DATE = 3

    def __init__(self, parent=None):
        super().__init__(parent)
        self._items = []
        # 类型文案只随语言变化（切换语言后重启生效）
        self._type_texts = (
            tr("file.type_file", "文件"),
            tr("file.type_folder", "文件夹"),
        )
        self._headers = (
            tr("file.col_name", "名称"),
            tr("file.col_type", "类型"),
            tr("file.col_size", "大小"),
            tr("file.col_date", "日期"),
        )

    def set_items(self, items):
        """整体替换数据（一次性 reset，适合整目录刷新/搜索/排序）。"""
        self.beginResetModel()
        self._items = list(items)
        self.endResetModel()

    def item_at(self, row):
        """返回指定行的原始文件字典，越界返回 None。"""
        if 0 <= row < len(self._items):
            return self._items[row]
        return None

    def rowCount(self, parent=QModelIndex()):  # noqa: N802 - Qt API
        return 0 if parent.isValid() else len(self._items)

    def columnCount(self, parent=QModelIndex()):  # noqa: N802 - Qt API
        return 0 if parent.isValid() else len(self._headers)

    def headerData(self, section, orientation, role=Qt.ItemDataRole.DisplayRole):  # noqa: N802
        if (
            orientation == Qt.Orientation.Horizontal
            and role == Qt.ItemDataRole.DisplayRole
            and 0 <= section < len(self._headers)
        ):
            return self._headers[section]
        return None

    def data(self, index, role=Qt.ItemDataRole.DisplayRole):
        if not index.isValid():
            return None
        item = self.item_at(index.row())
        if item is None:
            return None

        column = index.column()
        if role == Qt.ItemDataRole.DisplayRole:
            if column == self.COL_NAME:
                return item.get("FileName", "")
            if column == self.COL_TYPE:
                return self._type_texts[1 if _as_int(item.get("Type", 0)) == 1 else 0]
            if column == self.COL_SIZE:
                return format_file_size(_as_int(item.get("Size", 0)))
            if column == self.COL_DATE:
                ts = (
                    item.get("UpdateAt", item.get("updateAt", 0))
                    or item.get("CreateAt", item.get("createAt", 0))
                    or 0
                )
                return format_date_text(ts)
            return None

        if column == self.COL_NAME:
            if role == Qt.ItemDataRole.DecorationRole:
                if _as_int(item.get("Type", 0)) == 1:
                    return icon(FIF.FOLDER)
                return _file_icon(item.get("FileName", ""))
            if role == Qt.ItemDataRole.UserRole:
                return _as_int(item.get("FileId", 0))
            if role == Qt.ItemDataRole.UserRole + 1:
                return _as_int(item.get("Type", 0))
        return None

    def clear(self):
        self.set_items([])


class FileTableManager:
    """文件列表表格管理器。

    职责：渲染行、客户端排序、搜索过滤、空状态提示、按 ID 查找。
    不直接发起网络请求，由 FileInterface 驱动。
    """

    # 排序模式（与表头列号一致）
    SORT_NAME = 0
    SORT_SIZE = 2
    SORT_DATE = 3

    def __init__(self, table, state_label):
        self.table = table
        self.state_label = state_label
        # 使用 model/view 渲染，避免为每个单元格创建 QTableWidgetItem
        self.model = FileTableModel(table)
        table.setModel(self.model)
        # 当前目录完整列表（搜索过滤的基准数据）
        self.current_items = []
        # file_id -> 文件详情 索引（O(1) 查找）
        self.index_by_id = {}
        # 排序模式与方向
        self.sort_mode = self.SORT_NAME
        self.sort_ascending = True
        # 搜索文本（小写）
        self.search_text = ""

    # ---- 渲染 ----

    def set_items(self, items, update_cache=True):
        """渲染文件列表（一次 model reset，避免逐行创建控件/条目）。

        update_cache=False 时不覆盖 current_items/index_by_id，
        用于搜索过滤场景，避免过滤结果覆盖完整列表缓存。
        """
        if update_cache:
            self.current_items = items
            self.index_by_id = {
                str(item.get("FileId")): item for item in items
            }

        self.model.set_items(items)
        # 渲染后让名称列吸收多余宽度（窗口 resize 时也会调用）
        self.stretch_name_column()

    def clear_view(self):
        """清空显示行，但保留完整列表缓存（加载新目录时使用）。"""
        self.model.clear()

    def item_at(self, row):
        """返回当前显示行对应的文件字典。"""
        return self.model.item_at(row)

    def file_id_at(self, row):
        item = self.item_at(row)
        return _as_int(item.get("FileId", 0)) if item else 0

    def file_name_at(self, row):
        item = self.item_at(row)
        return item.get("FileName", "") if item else ""

    def file_type_at(self, row):
        item = self.item_at(row)
        return _as_int(item.get("Type", 0)) if item else 0

    # ---- 排序 ----

    def sort(self, items):
        """客户端排序：文件夹始终在前。"""
        folders = []
        files = []
        for item in items:
            if _as_int(item.get("Type", 0)) == 1:
                folders.append(item)
            else:
                files.append(item)

        reverse = not self.sort_ascending
        if self.sort_mode == self.SORT_NAME:  # 按名称
            key_func = lambda x: x.get("FileName", "").lower()
            folders.sort(key=key_func, reverse=reverse)
            files.sort(key=key_func, reverse=reverse)
        elif self.sort_mode == self.SORT_SIZE:  # 按大小
            folders.sort(key=lambda x: _as_int(x.get("Size", 0)), reverse=reverse)
            files.sort(key=lambda x: _as_int(x.get("Size", 0)), reverse=reverse)
        elif self.sort_mode == self.SORT_DATE:  # 按日期
            def _date_key(item):
                ts = (
                    item.get("UpdateAt", item.get("updateAt", 0))
                    or item.get("CreateAt", item.get("createAt", 0))
                    or 0
                )
                return _as_int(ts)

            folders.sort(key=_date_key, reverse=reverse)
            files.sort(key=_date_key, reverse=reverse)

        return folders + files

    # ---- 搜索 ----

    def apply_search(self, loading):
        """按当前 search_text 过滤并渲染（不覆盖完整列表缓存）。"""
        if not self.search_text:
            sorted_items = self.sort(self.current_items)
            self.set_items(sorted_items)
        else:
            filtered = [
                item for item in self.current_items
                if self.search_text in item.get("FileName", "").lower()
            ]
            sorted_items = self.sort(filtered)
            self.set_items(sorted_items, update_cache=False)
        self.update_state(len(sorted_items), loading)

    # ---- 空状态 ----

    def update_state(self, count, loading):
        """更新表格空状态/加载提示（覆盖层）。"""
        if count > 0:
            self.state_label.hide()
            return
        if self.search_text:
            self.state_label.setText(tr("file.state_no_result", "没有匹配的文件"))
        elif loading:
            self.state_label.setText(tr("file.state_loading", "加载中..."))
        else:
            self.state_label.setText(tr("file.state_empty", "此文件夹为空"))
        self.state_label.show()

    # ---- 查找 ----

    def find_by_id(self, file_id):
        """从当前目录索引中查找文件详情（O(1)）。"""
        return self.index_by_id.get(str(file_id))

    # ---- 列宽 ----

    def stretch_name_column(self):
        """让名称列吸收视口多余宽度。

        名称列允许用户手动调整（Interactive），但当表格视口比各列宽之和
        更宽时，把多余宽度分给名称列，避免右侧出现大片空白。
        用户手动拖窄后，下一次 resize 会重新填充（与默认 Stretch 行为一致）。
        """
        header = self.table.horizontalHeader()
        if header is None or header.count() == 0:
            return
        total = sum(header.sectionSize(i) for i in range(header.count()))
        viewport = header.viewport().width()
        extra = viewport - total
        if extra > 10:
            header.resizeSection(0, header.sectionSize(0) + extra)
