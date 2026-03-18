import os
import json
import pandas as pd


def convert_json_to_csv_xlsx():
    """
    将JSON三元组文件转换为CSV和XLSX格式
    """
    # 输入和输出目录
    json_input_dir = "./results"
    csv_output_dir = "./results(csv格式)"
    xlsx_output_dir = "./results(xlsx格式)"
    
    # 创建输出目录
    os.makedirs(csv_output_dir, exist_ok=True)
    os.makedirs(xlsx_output_dir, exist_ok=True)
    
    # 检查输入目录是否存在
    if not os.path.exists(json_input_dir):
        print(f"错误：输入目录 {json_input_dir} 不存在")
        return
    
    # 获取所有JSON文件
    json_files = [f for f in os.listdir(json_input_dir) if f.endswith('.json')]
    
    if not json_files:
        print(f"在目录 {json_input_dir} 中未找到JSON文件")
        return
    
    print(f"找到 {len(json_files)} 个JSON文件，开始转换...")
    
    # 处理每个JSON文件
    for json_file in json_files:
        json_path = os.path.join(json_input_dir, json_file)
        base_name = os.path.splitext(json_file)[0]
        
        try:
            # 读取JSON文件
            with open(json_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            # 准备数据列表
            rows = []
            
            # 获取文献名（从subdir字段提取）
            literature_name = json_file[:-5]  # 默认文献名为文件名去掉.json
            
            # 处理extracted_triples
            extracted_triples = data
            
            for triple_item in extracted_triples:
                paragraph = triple_item.get('paragraph', '')
                relations = triple_item.get('relations', [])
                data_triples = triple_item.get('data', [])
                fig_path = triple_item.get('fig_path', '')
                
                # 处理关系三元组（5元组）
                for relation in relations:
                    if len(relation) >= 5:
                        row = {
                            'Entity1': relation[0],
                            'Ontology1': relation[1], 
                            'Relation': relation[2],
                            'Entity2': relation[3],
                            'Ontology2': relation[4],
                            'type': 'relation',
                            'paragraph': paragraph,
                            'literature_name': literature_name,
                            'fig_path': fig_path
                        }
                        rows.append(row)
                
                # 处理数据三元组（5元组）
                for data_triple in data_triples:
                    if len(data_triple) >= 5:
                        row = {
                            'Entity1': data_triple[0],
                            'Ontology1': data_triple[1],
                            'Relation': data_triple[2], 
                            'Entity2': data_triple[3],
                            'Ontology2': data_triple[4],
                            'type': 'data',
                            'paragraph': paragraph,
                            'literature_name': literature_name,
                            'fig_path': fig_path
                        }
                        rows.append(row)
            
            # 创建DataFrame
            df = pd.DataFrame(rows)
            
            if df.empty:
                print(f"跳过 {json_file}：没有有效的三元组数据")
                continue
            
            # 保存为CSV
            csv_path = os.path.join(csv_output_dir, f"{base_name}.csv")
            df.to_csv(csv_path, index=False, encoding='utf-8-sig')
            
            # 保存为XLSX
            xlsx_path = os.path.join(xlsx_output_dir, f"{base_name}.xlsx")
            df.to_excel(xlsx_path, index=False, engine='openpyxl')
            
            print(f"已转换：{json_file} -> {len(rows)} 行数据")
            
        except Exception as e:
            print(f"处理文件 {json_file} 时出错：{e}")
            continue
    
    print("转换完成！")


if __name__ == "__main__":
    convert_json_to_csv_xlsx() 