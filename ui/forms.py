"""
表单组件模块
包含各种配置表单组件
"""
import os
from typing import List, Dict, Optional
from PySide2.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QFormLayout,
                               QLineEdit, QPushButton, QComboBox, QLabel, QFileDialog, QMessageBox)
import config

class ContainerConfigForm(QWidget):
    """
    车厢配置表单组件
    
    用于配置车厢的长、宽、高尺寸
    """
    
    
    def __init__(self):
        """
        初始化车厢配置表单
        """
        super().__init__()
        self._setup_ui()
        self.load_config()
    
    def _setup_ui(self) -> None:
        """设置UI组件"""
        form_layout = QFormLayout()
        
        # 车厢长度
        self.container_width = QLineEdit()
        form_layout.addRow("长度 (m):", self.container_width)
        
        # 车厢宽度
        self.container_height = QLineEdit()
        form_layout.addRow("宽度 (m):", self.container_height)
        
        # 车厢高度
        self.container_depth = QLineEdit()
        form_layout.addRow("高度 (m):", self.container_depth)
        
        self.setLayout(form_layout)
    
    def load_config(self) -> None:
        """从配置文件加载默认值"""
        whd = config.CONTAINER_CONFIG['WHD']
        self.container_width.setText(str(whd[0]))
        self.container_height.setText(str(whd[1]))
        self.container_depth.setText(str(whd[2]))
    
    def get_dimensions(self) -> tuple:
        """
        获取车厢尺寸
        
        Returns:
            (width, height, depth) 元组
        """
        try:
            width = float(self.container_width.text())
            height = float(self.container_height.text())
            depth = float(self.container_depth.text())
            return (width, height, depth)
        except ValueError:
            # 如果转换失败，返回配置文件的默认值
            return config.CONTAINER_CONFIG['WHD']
    
    def set_dimensions(self, width: float, height: float, depth: float) -> None:
        """
        设置车厢尺寸
        
        Args:
            width: 长度
            height: 宽度
            depth: 高度
        """
        self.container_width.setText(str(width))
        self.container_height.setText(str(height))
        self.container_depth.setText(str(depth))


class OrderConfigForm(QWidget):
    """
    订单配置表单组件
    
    支持动态添加/删除订单行
    """
        
    def __init__(self, parent: Optional[QWidget] = None):
        """
        初始化订单配置表单
        
        Args:
            parent: 父组件
        """
        super().__init__(parent)
        # 初始化品类
        import pandas as pd
        df = pd.read_csv(config.INPUT_FOLDER + 'productsInfo.csv')
        self.product_categories = df['material_name'].unique().tolist()
        
        self.order_rows: List[Dict] = []  # 存储所有订单行
        self._setup_ui()
        self.add_order_row()  # 初始化一行

        
    

    def _setup_ui(self) -> None:
        """设置UI组件"""
        main_layout = QVBoxLayout()
        
        # 订单行容器
        self.order_rows_layout = QVBoxLayout()
        main_layout.addLayout(self.order_rows_layout)
        
        # 添加/删除行按钮
        btn_layout = QHBoxLayout()
        
        add_row_btn = QPushButton("+")
        add_row_btn.setFixedSize(30, 25)
        add_row_btn.setToolTip("添加订单行")
        add_row_btn.clicked.connect(self.add_order_row)

        import_btn = QPushButton("文件导入")
        import_btn.setFixedSize(70, 25)
        import_btn.setToolTip("从CSV导入订单数据")
        import_btn.clicked.connect(self.import_from_csv)

        remove_row_btn = QPushButton("-")
        remove_row_btn.setFixedSize(30, 25)
        remove_row_btn.setToolTip("删除最后一行")
        remove_row_btn.clicked.connect(self.remove_order_row)
        
        btn_layout.addWidget(add_row_btn)
        btn_layout.addWidget(import_btn)
        btn_layout.addWidget(remove_row_btn)
        
        main_layout.addLayout(btn_layout)
        self.setLayout(main_layout)
    
    def add_order_row(self) -> None:
        """添加订单行"""
        row_layout = QHBoxLayout()
        
        # 品类下拉框
        category_combo = QComboBox()
        category_combo.addItems(self.product_categories)        
        category_combo.setFixedHeight(25)

        # 数量输入框
        quantity_input = QLineEdit()
        quantity_input.setPlaceholderText("数量")
        quantity_input.setText("100")        
        quantity_input.setFixedHeight(25)

        # 单位标签
        unit_label = QLabel("箱")
        unit_label.setStyleSheet("color: #555; margin-left: 0px;")

        row_layout.addWidget(category_combo)
        row_layout.addWidget(quantity_input)
        row_layout.addWidget(unit_label)
        
        # 保存这一行的组件
        row_data = {
            'layout': row_layout,
            'category': category_combo,
            'quantity': quantity_input
        }
        self.order_rows.append(row_data)
        self.order_rows_layout.addLayout(row_layout)    
    def remove_order_row(self) -> None:
        """删除最后一行订单"""
        if len(self.order_rows) > 1:  # 至少保留一行
            row_data = self.order_rows.pop()
            
            # 移除布局中的组件
            layout = row_data['layout']
            while layout.count():
                item = layout.takeAt(0)
                widget = item.widget()
                if widget:
                    widget.deleteLater()
            self.order_rows_layout.removeItem(layout)    

    def import_from_csv(self) -> None:
        data_dir = os.path.join(os.getcwd(), 'data') # TODO 迁移后改成绝对路径
        file_path, _ = QFileDialog.getOpenFileName(self, "选择订单CSV文件", data_dir, "CSV Files (*.csv)")
        if file_path:
            try:
                import pandas as pd
                df = pd.read_csv(file_path)
                if 'material_name' in df.columns and 'number' in df.columns:
                    orders = df[['material_name', 'number']].to_dict(orient='records')
                    self.set_order_data(orders)
                # 如果缺少列名，则直接以前两列作为导入项
                elif 'material_name' not in df.columns or 'number' not in df.columns:
                    orders = df.iloc[:, [0, 1]].to_dict(orient='records')
                    self.set_order_data(orders)
            except Exception as e:
                QMessageBox.warning(self, "导入错误", f"导入订单数据失败: {e}")
    
    def get_order_data(self) -> List[Dict[str, any]]:
        """
        获取订单数据
        
        Returns:
            订单数据列表，格式: [{'material_name': str, 'number': int}, ...]
        """
        orders = []
        for row_data in self.order_rows:
            category = row_data['category'].currentText()
            quantity_text = row_data['quantity'].text().strip()
            try:
                quantity = int(quantity_text)
                if quantity > 10000:
                    raise ValueError("订单输入数量过大")
                if quantity > 0:  # 只添加数量大于0的订单
                    orders.append({
                        'material_name': category,
                        'number': quantity
                    })
            except ValueError as e:
                raise ValueError(f"无效的订单数量输入: '{quantity_text}'")
        return orders
    
    def clear_orders(self) -> None:
        """清空所有订单行"""
        while len(self.order_rows) > 1:
            self.remove_order_row()
        
        # 重置第一行
        if self.order_rows:
            self.order_rows[0]['category'].setCurrentIndex(0)
            self.order_rows[0]['quantity'].setText("0")
    
    def set_order_data(self, orders: List[Dict[str, any]]) -> None:
        """
        设置订单数据
        
        Args:
            orders: 订单数据列表
        """
        self.clear_orders()
        
        for i, order in enumerate(orders):
            if i >= len(self.order_rows):
                self.add_order_row()
            
            row = self.order_rows[i]
            material_name = order.get('material_name', '420ml')
            index = row['category'].findText(material_name)
            if index >= 0:
                row['category'].setCurrentIndex(index)
            row['quantity'].setText(str(order.get('number', 0)))


# 功能配置表单
class FunctionConfigForm(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QFormLayout()
        # 膨胀尺寸
        self.expansion_input = QLineEdit()
        self.expansion_input.setText("1.0")
        self.expansion_input.setFixedWidth(90)
        self.expansion_input.setPlaceholderText("每垛膨胀尺寸")
        layout.addRow("膨胀尺寸(cm):", self.expansion_input)

        # 垛规划方法
        self.method_combo = QComboBox()
        self.method_combo.addItem("层固定", 1)
        self.method_combo.addItem("层可变", 0)
        self.method_combo.setFixedWidth(90)
        layout.addRow("垛规划方法", self.method_combo)
        self.setLayout(layout)

    def get_functionConfig(self):
        try:
            return (float(self.expansion_input.text()), self.method_combo.currentData())
        except ValueError:
            return (1.0, self.method_combo.currentData())  # 默认值