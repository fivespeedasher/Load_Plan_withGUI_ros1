#!/usr/bin/env python3
"""
装车规划系统 - 主程序入口
运行此文件启动装车规划GUI应用
"""
import os
os.environ["QT_API"] = "PySide2"
# 禁用shiboken2的导入钩子
import sys
sys.modules['shiboken2.support'] = None

# ROS路径设置
try:
    import rospkg
    rospack = rospkg.RosPack()
    pkg_path = rospack.get_path('load_plan_with_gui')
    # 添加包路径到sys.path以便导入ui和src模块
    sys.path.insert(0, pkg_path)
except ImportError:
    pass  # 非ROS环境，使用默认路径

import pandas as pd
import rospy
from PySide2.QtWidgets import QApplication
from ui import LoadingPlannerWindow

def main():
    """主程序入口函数"""
    # 初始化 ROS 节点
    rospy.init_node('load_plan_node')
    
    app = QApplication(sys.argv)
    window = LoadingPlannerWindow()
    sys.exit(app.exec_())

if __name__ == '__main__':
    main()
