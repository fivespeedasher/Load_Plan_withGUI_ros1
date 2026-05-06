"""
配置文件 - 装车规划系统
包含所有可配置的参数和常量
"""

# 数据路径配置
try:
    import rospkg
    import os
    rospack = rospkg.RosPack()
    pkg_path = rospack.get_path('load_plan_with_gui')
    INPUT_FOLDER = os.path.join(pkg_path, 'data/')
    OUTPUT_PATH = os.path.join(pkg_path, 'data/stacks.csv')
except ImportError:
    INPUT_FOLDER = 'data/'
    OUTPUT_PATH = 'data/stacks.csv'

# 容器配置 (单位: cm/kg)
CONTAINER_CONFIG = {
    'partno': 'loadded bin',
    'WHD': (13, 2.43, 2.5),  # 车厢深度、宽度、高度 单位m 
    'max_weight': 35080,
    'corner': 0,
    'put_type': 0
}

# 颜色配置
ITEM_COLORS = [
    '#FF0000',
    '#F9F903',
    '#477103', 
    '#07FA91', 
    '#4BD4EC', 
    '#076264',
    "#5787E7FA",
    "#098F53", "#7740CF", "#DF3ADC"
]

# 打包配置
PACKING_CONFIG = {
    'bigger_first': True,
    'distribute_items': False,
    'fix_point': True,  # 定点法确保码放稳定
    'check_stable': True,
    'support_surface_ratio': 0.75,
    # binding=[('server','cabint','wash')],
    # binding=['cabint','wash','server'],
    'number_of_decimals': 0,
    'put_order': 1 # 优先叠高
}

# 尺寸调整 (单位: cm)
EXPANSION_CM = 1.0  # 略微增加尺寸以避免装配问题

# 可视化配置
VISUALIZATION_CONFIG = {
    'alpha': 0.5,
    'write_num': False,
    'fontsize': 6,
    'legend': True
}

# 物品默认配置
ITEM_DEFAULT_CONFIG = {
    'typeof': 'cube',
    'weight': 1,  # dummy weight
    'level': 1,
    'loadbear': 100,
    'updown': False
}