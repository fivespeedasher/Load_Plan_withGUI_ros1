"""
装车规划计算引擎
负责执行装车算法计算和数据处理
"""
import time
from typing import Dict, List, Tuple
import matplotlib.pyplot as plt

import src.pallet_planner as pp
from src.py3dbp import Packer, Bin, Item, Painter
import config


class LoadingEngine:
    """装车计算引擎类"""
    
    def __init__(self, expansion_cm=None, method=None, bin_dimensions=None):
        self.packer = None
        self.pallet_plan_results = None
        self.calculation_time = 0
        self.plan_lines = []
        # 使用传入参数或配置文件默认值
        self.expansion_cm = expansion_cm if expansion_cm is not None else config.EXPANSION_CM
        self.method = method if method is not None else 0
        self.bin_dimensions = bin_dimensions if bin_dimensions is not None else config.CONTAINER_CONFIG['WHD']
        
    def load_stacks_from_csv(self, csv_path: str) -> List[Dict]:
        """
        从CSV文件加载堆垛数据
        
        Args:
            csv_path: CSV文件路径
            
        Returns:
            堆垛数据列表
        """
        import pandas as pd
        stacks_df = pd.read_csv(csv_path)
        stacks = []
        
        for idx, stacks_row in stacks_df.iterrows():
            stacks.append({
                'material_name': stacks_row['material_name'],
                'number': stacks_row['number'],
                'layers': stacks_row['layers'],
                'stack_length': float(stacks_row['stack_length']) / 10,  # convert mm to cm
                'stack_width': float(stacks_row['stack_width']) / 10,
                'stack_height': float(stacks_row['stack_height']) / 10,
                'stacks_num': stacks_row['stacks_num'],
                'color': config.ITEM_COLORS[idx % len(config.ITEM_COLORS)]
            })
        
        return stacks
    
    def create_packer(self):
        """创建并配置打包器"""
        self.packer = Packer()
        
        # 添加容器
        box = Bin(
            partno=config.CONTAINER_CONFIG['partno'],
            WHD=tuple(dim * 100 for dim in config.CONTAINER_CONFIG['WHD']), # m to cm
            max_weight=config.CONTAINER_CONFIG['max_weight'],
            corner=config.CONTAINER_CONFIG['corner'],
            put_type=config.CONTAINER_CONFIG['put_type']
        )
        self.packer.addBin(box)
    
    def add_items_from_stacks(self, stacks: List[Dict]):
        """
        从堆垛数据添加物品到打包器
        
        Args:
            stacks: 堆垛数据列表
        """
        for stack in stacks:
            for i in range(stack['stacks_num']):
                self.packer.addItem(Item(
                    partno='{}_{}层_{}'.format(stack['material_name'], stack['layers'], i+1),
                    name=f'{stack["material_name"]}',
                    typeof=config.ITEM_DEFAULT_CONFIG['typeof'],
                    WHD=(
                        stack['stack_length'] + self.expansion_cm,
                        stack['stack_width'] + self.expansion_cm,
                        stack['stack_height']
                    ),
                    weight=config.ITEM_DEFAULT_CONFIG['weight'],
                    layers=stack['layers'],
                    level=config.ITEM_DEFAULT_CONFIG['level'],
                    loadbear=config.ITEM_DEFAULT_CONFIG['loadbear'],
                    updown=config.ITEM_DEFAULT_CONFIG['updown'],
                    color=stack['color']
                ))
    
    def execute_packing(self):
        """执行装车计算"""
        start_time = time.time()
        
        self.packer.pack(**config.PACKING_CONFIG)
        
        self.calculation_time = time.time() - start_time
    
    def print_results(self):
        """打印计算结果"""
        load_info = {}
        for box in self.packer.bins:
            volume = box.width * box.height * box.depth
            print(":::::::::::", box.string())

            print("FITTED ITEMS:")
            volume_t = 0
            volume_f = 0
            unfitted_count = {}

            for item in box.items:
                print("partno : ", item.partno)
                print("type : ", item.name)
                print("color : ", item.color)
                print("position : ", item.position)
                print("rotation type : ", item.rotation_type)
                print("W*H*D : ", str(item.width) + '*' + str(item.height) + '*' + str(item.depth))
                print("volume : ", float(item.width) * float(item.height) * float(item.depth))
                print("weight : ", float(item.weight))
                volume_t += float(item.width) * float(item.height) * float(item.depth)
                print("***************************************************")
            print("***************************************************")
            
            print("UNFITTED ITEMS:")
            for item in box.unfitted_items:
                part_split = item.partno.split('_')
                if len(part_split) >= 2:
                    key = f'{part_split[0]}_{part_split[1]}'
                    unfitted_count[key] = unfitted_count.get(key, 0) + 1
                # print("partno : ", item.partno)
                # print("type : ", item.name)
                # print("color : ", item.color)
                # print("W*H*D : ", str(item.width) + '*' + str(item.height) + '*' + str(item.depth))
                # print("volume : ", float(item.width) * float(item.height) * float(item.depth))
                # print("weight : ", float(item.weight))
                # volume_f += float(item.width) * float(item.height) * float(item.depth)
                # unfitted_name += '{},'.format(item.partno)
            #     print("***************************************************")
            # print("***************************************************")
            unfitted_name = ','.join([f'{k}*{v}' for k, v in unfitted_count.items()])
            print('space utilization : {}%'.format(round(volume_t / float(volume) * 100, 2)))
            print('residual volumn : ', float(volume) - volume_t)
            print('unpack item : ', unfitted_name)
            print('unpack item volumn : ', volume_f)
            print("gravity distribution : ", box.gravity)
            print('used time : ', self.calculation_time)
            load_info = {
                '未装载': unfitted_name,
                '容积率': str(round(volume_t / float(volume) * 100, 2))+'%'}
        return load_info
    
    def generate_visualization(self) -> plt.Figure:
        """
        生成可视化图形
        
        Returns:
            matplotlib Figure对象
        """
        for box in self.packer.bins:
            painter = Painter(box)
            painter.plotBoxAndItems(
                title=box.partno,
                **config.VISUALIZATION_CONFIG
            )
        
        return plt.gcf()
    
    def run_complete_calculation(self) -> Tuple[plt.Figure, Dict]:
        """
        执行完整的装车规划计算流程
        
        Returns:
            (figure对象, 托盘规划结果)
        """
        # 1. 生成打包计划
        self.pallet_plan_results = pp.packing_plan_main(
            input_folder=config.INPUT_FOLDER,
            output_path=config.OUTPUT_PATH,
            method=self.method,
            bin_height_mm=self.bin_dimensions[2] * 1000  # m to mm
        )
        
        # 2. 创建装载容器
        self.create_packer()
        
        # 3. 加载堆垛数据
        stacks = self.load_stacks_from_csv(config.OUTPUT_PATH)
        
        # 4. 添加物品
        self.add_items_from_stacks(stacks)
        
        # 5. 执行装车计算
        self.execute_packing()
        
        # 6. 打印结果
        load_info_dic = self.print_results()
        
        # 7. 生成可视化
        fig = self.generate_visualization()
        
        # 8. 打印托盘安排结果
        self.plan_lines = pp.string_packing_plan(self.pallet_plan_results)
        pp.print_packing_plan(self.plan_lines)
        
        return fig, self.plan_lines, load_info_dic
