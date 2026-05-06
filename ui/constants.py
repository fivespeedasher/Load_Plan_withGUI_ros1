"""
UI常量和样式配置
"""

# 窗口尺寸
WINDOW_WIDTH = 1400
WINDOW_HEIGHT = 800
CONTROL_PANEL_MAX_WIDTH = 250
CONTROL_PANEL_MIN_WIDTH = 200
RESULT_PANEL_MAX_WIDTH = 250
RESULT_PANEL_MIN_WIDTH = 200

# 分割器比例
SPLITTER_RATIO_CONTROL = 1
SPLITTER_RATIO_CANVAS = 5
SPLITTER_RATIO_RESULT = 1

# 按钮样式
BUTTON_STYLE_PRIMARY = (
    "padding: 8px; font-size: 14px; "
    "background-color: {0}; color: {1};".format("#121212", "#FFFFFF")
)
BUTTON_STYLE_SECONDARY = "padding: 8px; font-size: 14px;"

# 标题样式
TITLE_STYLE = "font-size: 16px; font-weight: bold; padding: 10px;"
SUB_TITLE_STYLE = "font-size: 14px; font-weight: bold; padding: 5px; color: #333;"

# 结果面板样式
RESULT_ITEM_STYLE = "font-size: 12px; padding: 5px; background-color: #f5f5f5; border-radius: 3px; margin: 2px;"
RESULT_VALUE_STYLE = "font-size: 13px; font-weight:nomal; color: black;"
RESULT_KEY_STYLE = "font-size: 13px; font-weight: bold; color: #2196F3;"
RESULT_LABEL_STYLE = "font-size: 11px; color: #666;"
RESULT_SECTION_STYLE = "border: 1px solid #ddd; border-radius: 5px; padding: 10px; margin: 5px;"

# 状态反馈框样式
STATUS_BOX_STYLE = "font-size: 12px; padding: 10px; border-radius: 5px; margin: 5px; text-align: center;"
STATUS_DEFAULT = "background-color: white; color: black; border: 1px solid #ddd;"
STATUS_SUCCESS = "background-color: #e8f5e9; color: #2e7d32; border: 1px solid #4caf50;"
STATUS_ERROR = "background-color: #ffebee; color: #c62828; border: 1px solid #f44336;"
STATUS_WARNING = "background-color: #fff3e0; color: #e65100; border: 1px solid #ff9800;"
STATUS_INFO = "background-color: #e3f2fd; color: #1565c0; border: 1px solid #2196f3;"

# 可折叠盒子样式
COLLAPSIBLE_BOX_STYLE = "text-align: left; font-size: 12px; padding: 5px;"

# 按钮尺寸
SMALL_BUTTON_SIZE = (50, 25)

# 图标
ICON_CONTAINER = ""
ICON_ORDER = ""
ICON_STATISTICS = ""
ICON_PALLET = ""
ICON_UTILIZATION = ""
ICON_FUNCTION = ""

# 间距
SPACING_SMALL = 10
SPACING_NONE = 0
