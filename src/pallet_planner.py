import math

# 项目调用运行
import config
BIN_HEIGHT_MM = config.CONTAINER_CONFIG['WHD'][2] * 1000  # 理想堆高2.4米，单位mm

# 独立运行
BIN_HEIGHT_MM = 2400  # 理想堆高2.4米，单位mm

def method_changable_layer(order_path='data/order.csv', prod_path='data/productsInfo.csv', bin_height_mm=BIN_HEIGHT_MM):
    import pandas as pd
    order_df = pd.read_csv(order_path)
    prod_df = pd.read_csv(prod_path)
    results = []
    for idx, order in order_df.iterrows():
        material_name = order['material_name']
        number = order['number']
        prod = prod_df[prod_df['material_name'] == material_name].iloc[0]
        height = prod['height']
        n_a_layer = prod['n_a_layer']
        min_layer = prod['layers']
        max_layer = int(bin_height_mm // height)
        layer_length, layer_width = prod['layer_length'], prod['layer_width']
        left = number

        allocation = {}
        per_pallet_max = n_a_layer * max_layer
        pallet_num_max = left // per_pallet_max
        temp_left = left - pallet_num_max * per_pallet_max

        if pallet_num_max > 0:
            allocation[max_layer] = pallet_num_max

        # 优化剩余箱子分配，直到剩余小于一层
        while temp_left >= n_a_layer:
            found = False
            for i in range(1, max_layer - min_layer + 1):
                target_layer = max_layer - i
                if target_layer < min_layer:
                    break
                boxes_per_target = n_a_layer * target_layer
                need_boxes = boxes_per_target - temp_left
                if need_boxes <= 0:
                    allocation[target_layer] = allocation.get(target_layer, 0) + 1
                    temp_left -= boxes_per_target
                    found = True
                    break
                elif need_boxes <= i * n_a_layer and allocation.get(max_layer, 0) >= i:
                    allocation[max_layer] -= i
                    if allocation[max_layer] == 0:
                        del allocation[max_layer]
                    allocation[target_layer] = allocation.get(target_layer, 0) + i + 1
                    temp_left = temp_left + i * per_pallet_max - (i + 1) * boxes_per_target
                    found = True
                    break
            if not found:
                break

        # 收集结果
        result = {
            'material_name': material_name,
            'number': number,
            'n_a_layer': n_a_layer,
            'height': height,
            'layer_length': layer_length,
            'layer_width': layer_width,
            'max_layer': max_layer,
            'allocation': dict(sorted(allocation.items(), reverse=True)),
            'left': temp_left
        }
        results.append(result)
    return results

def method_fixed_layer(order_path='data/order.csv', prod_path='data/productsInfo.csv', bin_height_mm=BIN_HEIGHT_MM):
    import pandas as pd
    order_df = pd.read_csv(order_path)
    prod_df = pd.read_csv(prod_path)
    results = []
    for idx, order in order_df.iterrows():
        material_name = order['material_name']
        number = order['number']
        prod = prod_df[prod_df['material_name'] == material_name].iloc[0]
        height = prod['height']
        n_a_layer = prod['n_a_layer']
        min_layer = prod['layers']
        max_layer = int(bin_height_mm // height)
        layer_length, layer_width = prod['layer_length'], prod['layer_width']
        left = number

        allocation = {}
        per_pallet_max = n_a_layer * max_layer
        pallet_num_max = left // per_pallet_max
        temp_left = left - pallet_num_max * per_pallet_max

        if pallet_num_max > 0:
            allocation[max_layer] = pallet_num_max
        
        # 分配剩余箱子为单层堆垛
        if temp_left >= n_a_layer:
            allocation[1] = temp_left // n_a_layer
            temp_left = temp_left % n_a_layer
        
        # 收集结果
        result = {
            'material_name': material_name,
            'number': number,
            'n_a_layer': n_a_layer,
            'height': height,
            'layer_length': layer_length,
            'layer_width': layer_width,
            'max_layer': max_layer,
            'allocation': dict(sorted(allocation.items(), reverse=True)),
            'left': temp_left
        }
        results.append(result)
    return results

def print_packing_plan(lines):
    for line in lines:
        print(line)

def string_packing_plan(results):
        lines = []
        for res in results:
            lines.append(f'【{res["material_name"]}】')
            for layer, num in res['allocation'].items():
                lines.append(f'  {layer}层：{num}垛')
            if res['left'] > 0:
                lines.append(f'  剩余箱数：{res["left"]}箱')
            lines.append('-' * 30)
        return lines

def plan_to_csv(results, output_path='data/stacks.csv'):
    import pandas as pd
    rows = []
    for res in results:
        for layers, num in res['allocation'].items():
            rows.append({
                'material_name': res['material_name'],
                'number': res['n_a_layer'] * layers * num,
                'layers': layers,
                'stack_length': res['layer_length'],
                'stack_width': res['layer_width'],
                'stack_height': res['height'] * layers,
                'stacks_num': num,
                'left': res['left']
            })
    df = pd.DataFrame(rows)
    df.to_csv(output_path, index=False, encoding='utf-8-sig')

def packing_plan_main(input_folder, output_path, method, bin_height_mm=BIN_HEIGHT_MM):
    """
    packing_plan_main 的 Docstring

    :param method: 0为可变层数不混叠法，1为定层数混叠法
    """
    if method == 0:
        results = method_changable_layer(order_path=input_folder + 'order.csv', prod_path=input_folder + 'productsInfo.csv', bin_height_mm=bin_height_mm)
    if method == 1:
        results = method_fixed_layer(order_path=input_folder + 'order.csv', prod_path=input_folder + 'productsInfo.csv', bin_height_mm=bin_height_mm)
    # print_packing_plan(results)
    plan_to_csv(results, output_path=output_path)
    return results

if __name__ == "__main__":
    results = packing_plan_main(input_folder='data/', output_path='data/stacks.csv', method=1)
    plan_lines = string_packing_plan(results)
    print_packing_plan(plan_lines)