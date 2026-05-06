"""
通用UI组件模块
包含可复用的自定义控件
"""
from typing import Optional
from PySide2.QtWidgets import QWidget, QVBoxLayout, QPushButton
from PySide2.QtCore import Signal
from . import constants as ui_const


class CollapsibleBox(QWidget):
    """
    可折叠的组件盒子
    
    提供标题栏按钮控制内容区域的显示/隐藏
    """
    
    
    def __init__(self, title: str = "", parent: Optional[QWidget] = None) -> None:
        """
        初始化可折叠盒子
        
        Args:
            title: 标题栏文本
            parent: 父组件
        """
        super().__init__(parent)
        self._setup_ui(title)
    
    def _setup_ui(self, title: str) -> None:
        """设置UI组件"""
        self.toggle_button = QPushButton(title)
        self.toggle_button.setCheckable(True)
        self.toggle_button.setChecked(True)
        self.toggle_button.setStyleSheet(ui_const.COLLAPSIBLE_BOX_STYLE)
        self.toggle_button.clicked.connect(self._on_toggle)

        self.content_area = QWidget()
        self.content_layout = QVBoxLayout()
        self.content_area.setLayout(self.content_layout)
        
        layout = QVBoxLayout()
        layout.setSpacing(ui_const.SPACING_NONE)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.toggle_button)
        layout.addWidget(self.content_area)
        self.setLayout(layout)

        self.toggle_button.setStyleSheet("""
            QPushButton {{
                background-color: {0};  /* 未按下颜色 */
            }}
            QPushButton:pressed {{
                background-color: {1};  /* 鼠标按下时的颜色 */
            }}
            """.format("white", "lightgrey"))
    
    def _on_toggle(self) -> None:
        """切换折叠状态"""
        is_checked = self.toggle_button.isChecked()
        self.content_area.setVisible(is_checked)
    
    def add_widget(self, widget: QWidget) -> None:
        """
        添加子组件到内容区域
        
        Args:
            widget: 要添加的组件
        """
        self.content_layout.addWidget(widget)
    
    def set_expanded(self, expanded: bool) -> None:
        """
        设置展开/折叠状态
        
        Args:
            expanded: True为展开，False为折叠
        """
        self.toggle_button.setChecked(expanded)
        self.content_area.setVisible(expanded)
    
    def is_expanded(self) -> bool:
        """返回当前是否处于展开状态"""
        return self.toggle_button.isChecked()
