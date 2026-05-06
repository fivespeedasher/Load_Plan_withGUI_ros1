"""
GUI主窗口模块
使用PySide2实现装车规划可视化界面
"""
import os
import sys
from typing import Optional
import importlib

from PySide2.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                               QSplitter, QPushButton, QLabel, QScrollArea)
from PySide2.QtCore import Qt
from matplotlib.backends.backend_qt5agg import FigureCanvas
from matplotlib.figure import Figure

from src.loading_engine import LoadingEngine
import config
from .widgets import CollapsibleBox
from .forms import ContainerConfigForm, OrderConfigForm, FunctionConfigForm


from . import constants as ui_const


class LoadingPlannerWindow(QMainWindow):
    """
    装车规划主窗口
    
    主要功能:
    - 配置车厢尺寸
    - 配置订单信息
    - 执行装车计算
    - 可视化显示结果
    """
    
    def __init__(self, *args, **kwargs):
        """初始化主窗口"""
        super().__init__(*args, **kwargs)
        self.setWindowTitle("Loading Plan Visualizer")
        self.resize(ui_const.WINDOW_WIDTH, ui_const.WINDOW_HEIGHT)
        self._status_text = "等待计算..."
        self.engine = LoadingEngine()
        
        # 初始化界面
        self._initialize_ui()

    @property # getter
    def status_text(self):
        return self._status_text

    @status_text.setter # 赋值后自动执行
    def status_text(self, value):
        self._status_text = value
        if hasattr(self, "status_label"): # 确保status_label已创建，避免报错
            self.status_label.setText(value)

    def _initialize_ui(self) -> None:
        """初始化用户界面"""
        main_widget = QWidget()
        self.setCentralWidget(main_widget)

        # 左侧控制面板
        control_panel = self._create_control_panel()

        # 中间可视化区域
        self.canvas_widget = QWidget()
        canvas_layout = QVBoxLayout()
        self.canvas_widget.setLayout(canvas_layout)
        self.canvas_widget.setStyleSheet("background-color: white;")

        # 右侧结果栏
        result_panel = self._create_result_panel()

        # 添加到分割器
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(control_panel)
        splitter.addWidget(self.canvas_widget)
        splitter.addWidget(result_panel)
        splitter.setStretchFactor(0, ui_const.SPLITTER_RATIO_CONTROL)
        splitter.setStretchFactor(1, ui_const.SPLITTER_RATIO_CANVAS)
        splitter.setStretchFactor(2, ui_const.SPLITTER_RATIO_RESULT)

        # 设置主布局
        main_layout = QHBoxLayout()
        main_layout.addWidget(splitter)
        main_widget.setLayout(main_layout)

        self.show()
    
    def _create_control_panel(self) -> QWidget:
        """创建左侧控制面板"""
        panel = QWidget()
        panel.setMaximumWidth(ui_const.CONTROL_PANEL_MAX_WIDTH)
        panel.setMinimumWidth(ui_const.CONTROL_PANEL_MIN_WIDTH)
        
        layout = QVBoxLayout()
        
        # 标题
        title_label = QLabel("参数配置")
        title_label.setStyleSheet(ui_const.TITLE_STYLE)
        layout.addWidget(title_label)
        
        # 创建滚动区域
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout()
        
        # 车厢配置可折叠组
        container_box = CollapsibleBox(f"{ui_const.ICON_CONTAINER} 车厢配置")
        self.container_form = ContainerConfigForm()
        container_box.add_widget(self.container_form)
        scroll_layout.addWidget(container_box)
        
        # 订单配置可折叠组
        order_box = CollapsibleBox(f"{ui_const.ICON_ORDER} 订单配置")
        self.order_form = OrderConfigForm()
        order_box.add_widget(self.order_form)
        scroll_layout.addWidget(order_box)

        # 功能配置可折叠组
        function_box = CollapsibleBox(f"{ui_const.ICON_FUNCTION} 功能配置")
        self.function_form = FunctionConfigForm()
        function_box.add_widget(self.function_form)
        scroll_layout.addWidget(function_box)

        # 添加弹性空间
        scroll_layout.addStretch()
        scroll_content.setLayout(scroll_layout)
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)
        
        # 底部按钮
        btn_layout = self._create_action_buttons()
        layout.addLayout(btn_layout)
        
        panel.setLayout(layout)
        return panel
    
    def _create_result_panel(self) -> QWidget:
        """创建右侧结果展示面板"""
        panel = QWidget()
        panel.setMaximumWidth(ui_const.RESULT_PANEL_MAX_WIDTH)
        panel.setMinimumWidth(ui_const.RESULT_PANEL_MIN_WIDTH)

        layout = QVBoxLayout()

        # 标题
        title_label = QLabel("计算结果")
        title_label.setStyleSheet(ui_const.TITLE_STYLE)
        layout.addWidget(title_label)

        # 创建滚动区域
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout()

        # 规划信息
        self.stats_box = CollapsibleBox(f"{ui_const.ICON_STATISTICS} 规划数据")
        scroll_layout.addWidget(self.stats_box)

        # 装载情况
        self.pallet_box = CollapsibleBox(f"{ui_const.ICON_PALLET} 装载情况")
        scroll_layout.addWidget(self.pallet_box)
        # 添加弹性空间
        scroll_layout.addStretch()
        scroll_content.setLayout(scroll_layout)
        scroll.setWidget(scroll_content)
        layout.addWidget(scroll)

        # 状态反馈框（固定在底部，支持滚动）
        self.status_label = QLabel(self._status_text)
        self.status_label.setStyleSheet(ui_const.STATUS_BOX_STYLE + ui_const.STATUS_DEFAULT)
        self.status_label.setWordWrap(True)
        self.status_label.setMinimumHeight(40)
        self.status_label.setAlignment(Qt.AlignTop)
        status_scroll = QScrollArea()
        status_scroll.setWidgetResizable(True)
        status_scroll.setWidget(self.status_label)
        status_scroll.setMaximumHeight(100)  # 可调整最大高度
        layout.addWidget(status_scroll)

        panel.setLayout(layout)
        return panel
    
    def _create_planning_widget(self, msg_lines) -> QWidget:
        """包含：各品类的垛层级和垛数量"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(ui_const.SPACING_SMALL)
        title_flag = True
        for line in msg_lines:
            line_label = QLabel(line)
            if title_flag:
                line_label.setStyleSheet(ui_const.RESULT_KEY_STYLE)
                title_flag = False
            else:
                line_label.setStyleSheet(ui_const.RESULT_VALUE_STYLE)
            line_label.setWordWrap(True)
            layout.addWidget(line_label)
            if line.startswith('--'):
                title_flag = True
        
        widget.setLayout(layout)
        return widget
    
    def _create_loading_info_widget(self, msg_dic) -> QWidget:
        """包含：容积率、未装载垛"""
        widget = QWidget()
        layout = QVBoxLayout()
        layout.setSpacing(ui_const.SPACING_SMALL)
        for key, value in msg_dic.items():
            # value中逗号后自动换行
            value_str = str(value).replace(',', ',<br>')
            label = QLabel()
            label.setText(f'<span style="font-size:13px; color:#2196F3; font-weight:bold;">{key}：</span><span style="color:#000000;">{value_str}</span>')
            label.setWordWrap(True)
            label.setTextFormat(Qt.RichText)
            layout.addWidget(label)
        widget.setLayout(layout)
        return widget
    
    def _create_info_item(self, label: str, value: str) -> QWidget:
        """创建单个信息展示项"""
        container = QWidget()
        container.setStyleSheet(ui_const.RESULT_ITEM_STYLE)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(5, 5, 5, 5)
        layout.setSpacing(2)
        
        # 标签
        label_widget = QLabel(label)
        label_widget.setStyleSheet(ui_const.RESULT_LABEL_STYLE)
        
        # 值
        value_widget = QLabel(value)
        value_widget.setStyleSheet(ui_const.RESULT_VALUE_STYLE)
        
        layout.addWidget(label_widget)
        layout.addWidget(value_widget)
        
        container.setLayout(layout)
        
        # 存储value_widget以便后续更新
        container.value_widget = value_widget
        
        return container

    def _create_action_buttons(self) -> QVBoxLayout:
        """创建操作按钮布局"""
        btn_layout = QVBoxLayout()
        btn_layout.setSpacing(ui_const.SPACING_SMALL)
        
        self.calc_button = QPushButton("开始计算")
        self.calc_button.setStyleSheet(ui_const.BUTTON_STYLE_PRIMARY)
        self.calc_button.clicked.connect(self._run_calculation)
        
        self.reset_button = QPushButton("重置参数")
        self.reset_button.setStyleSheet(ui_const.BUTTON_STYLE_SECONDARY)
        self.reset_button.clicked.connect(self._reset_parameters)
        
        btn_layout.addWidget(self.calc_button)
        btn_layout.addWidget(self.reset_button)
        
        return btn_layout
    
    def _clear_collapsible_box(self, box):
        # 通用清空CollapsibleBox内容方法
        layout = box.content_area.layout()
        if layout is not None:
            while layout.count():
                item = layout.takeAt(0)
                widget = item.widget()
                if widget is not None:
                    widget.setParent(None)
    
    def _run_calculation(self) -> None:
        """执行装车计算"""
        # 禁用按钮，显示计算中状态
        self.calc_button.setEnabled(False)
        self.calc_button.setText("计算中...")
        self.status_text = "计算中，请稍候..."

        try:
            # 更新车厢配置
            dimensions = self.container_form.get_dimensions()
            config.CONTAINER_CONFIG['WHD'] = dimensions # TODO config文件更新机制是怎么样的？

            # 获取订单数据并保存到CSV
            order_data = self.order_form.get_order_data()
            if order_data:
                import pandas as pd
                order_df = pd.DataFrame(order_data)
                order_df.to_csv(config.INPUT_FOLDER + 'order.csv', index=False)

            # 获取功能参数
            expansion_cm, method = self.function_form.get_functionConfig()

            # 计算
            self.engine = LoadingEngine(expansion_cm=expansion_cm, method=method, bin_dimensions=dimensions)
            fig, plan_lines, load_info_dic = self.engine.run_complete_calculation()

            # 显示plan_lines到右侧规划数据区域
            # 先清空原有内容
            self.stats_box.clear_widgets() if hasattr(self.stats_box, 'clear_widgets') else self._clear_collapsible_box(self.stats_box)
            self.stats_box.add_widget(self._create_planning_widget(plan_lines))
            # 显示load_info_dic到右侧装载信息区域
            self.pallet_box.clear_widgets() if hasattr(self.pallet_box, 'clear_widgets') else self._clear_collapsible_box(self.pallet_box)
            self.pallet_box.add_widget(self._create_loading_info_widget(load_info_dic))

            # 更新可视化显示
            self._update_visualization(fig)
            self.status_text = "计算完成。"

        except Exception as e:
            self.status_text = f"计算出错: {e}"
            print(f"计算出错: {e}")
            return
        finally:
            self.calc_button.setEnabled(True)
            self.calc_button.setText("开始计算")

    def _update_visualization(self, fig: Figure) -> None:
        """
        更新可视化显示
        
        Args:
            fig: matplotlib图形对象
        """
        # 清除旧的画布
        layout = self.canvas_widget.layout()
        for i in reversed(range(layout.count())):
            widget = layout.itemAt(i).widget()
            if widget:
                widget.setParent(None)
        
        # 添加新的画布
        canvas = FigureCanvas(fig)
        layout.addWidget(canvas)
    
    def _reset_parameters(self) -> None:
        """重置参数到默认值"""
        # 重新加载配置文件的默认值
        importlib.reload(config)
        
        # 重置车厢配置
        self.container_form.load_config()
        
        # 重置订单配置
        self.order_form.clear_orders()

