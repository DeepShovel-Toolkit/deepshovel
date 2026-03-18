import os
import json
import re

results_dir = "./三元组"
parsed_dir = "./文献/解析后文献资料"
save_dir = "./results"
cnt = 0

os.makedirs(save_dir, exist_ok=True)

for results_json in os.listdir(results_dir):
    doc_name = results_json.split(".")[0]
    # 查找匹配的目录
    matching_dir = None
    for dir_name in os.listdir(parsed_dir):
        if dir_name.startswith(doc_name):
            matching_dir = dir_name
            break
    
    if matching_dir is None:
        print(f"未找到匹配的目录: {doc_name}")
        continue
        
    parsed_md_file = os.path.join(parsed_dir, matching_dir, "auto", matching_dir + ".md")
    
    if not os.path.exists(parsed_md_file):
        print(f"文件不存在: {parsed_md_file}")
        continue
        
    with open(parsed_md_file, "r") as f:
        parsed_md = f.read()
    parsed_md_lines = parsed_md.split("\n")
    fig_paths = {}

    for i, line in enumerate(parsed_md_lines):
        try:
            if line.startswith("Fig"):
                # 使用正则表达式提取"Fig"或"Figure"后面的数字
                match = re.search(r"(?:Fig\.?|Figure)\s*(\d+)", line)
                if match:
                    fig_num = match.group(1)
                else:
                    fig_num = None
                line_before = parsed_md_lines[i-1] if len(parsed_md_lines[i-1]) != 0 else parsed_md_lines[i-2]
                line_after = parsed_md_lines[i+1] if len(parsed_md_lines[i+1]) != 0 else parsed_md_lines[i+2]
                if line_before.startswith("![]"):
                    fig_paths[f"{fig_num}"] = os.path.join(parsed_dir, matching_dir, "auto", line_before.split("(")[1].split(")")[0])
                elif line_after.startswith("![]"):
                    fig_paths[f"{fig_num}"] = os.path.join(parsed_dir, matching_dir, "auto", line_after.split("(")[1].split(")")[0])
        except:
            pass
    with open(os.path.join(results_dir, results_json), "r") as f:
        results = json.load(f)
    extracted_triples = results["extracted_triples"]
    all_figs = []
    for p in extracted_triples:
        para = p["paragraph"]
        if 'Fig' in para or 'Figure' in para:
            all_figs.append(p)
    results = []
    for fig in all_figs:
        p = fig["paragraph"]
        # 使用findall找到所有匹配的Fig. x或Figure x
        matches = re.findall(r"Fig\. (\d+)|Figure (\d+)", p)
        if matches:
            # 去重：只保留唯一的图片编号
            unique_fig_indices = set()
            for match in matches:
                # match是一个元组，包含两个组，其中一个会是None
                fig_index = match[0] if match[0] else match[1]
                unique_fig_indices.add(fig_index)
            
            # 为每个唯一的图片编号创建一个结果
            for fig_index in unique_fig_indices:
                if fig_index in fig_paths:
                    fig_copy = fig.copy()  # 创建副本避免修改原数据
                    fig_copy["fig_path"] = fig_paths[fig_index]
                    results.append(fig_copy)

    all_tables = []
    for p in extracted_triples:
        para = p["paragraph"]
        if 'Table' in para:
            all_tables.append(p)

    table_paths = {}
    for i, line in enumerate(parsed_md_lines):
        try:
            if line.startswith("Table"):
                # 使用正则表达式提取"Table"后面的数字
                match = re.search(r"(?:Table\.?)\s*(\d+)", line)
                if match:
                    fig_num = match.group(1)
                else:
                    fig_num = None
                line_before = parsed_md_lines[i-1] if len(parsed_md_lines[i-1]) != 0 else parsed_md_lines[i-2]
                line_after = parsed_md_lines[i+1] if len(parsed_md_lines[i+1]) != 0 else parsed_md_lines[i+2]
                if line_before.startswith("![]"):
                    table_paths[f"{fig_num}"] = os.path.join(parsed_dir, matching_dir, "auto", line_before.split("(")[1].split(")")[0])
                elif line_after.startswith("![]"):
                    table_paths[f"{fig_num}"] = os.path.join(parsed_dir, matching_dir, "auto", line_after.split("(")[1].split(")")[0])
        except:
            pass

    for table in all_tables:
        p = table["paragraph"]
        # 使用findall找到所有匹配的Table. x或Table x
        matches = re.findall(r"Table\.?\s*(\d+)", p)
        
        if matches:
            # 去重：只保留唯一的表格编号
            unique_table_indices = set()
            for match in matches:
                # match现在是一个字符串，不是元组
                table_index = match
                unique_table_indices.add(table_index)
            
            # 为每个唯一的表格编号创建一个结果
            for table_index in unique_table_indices:
                if table_index in table_paths:
                    table_copy = table.copy()  # 创建副本避免修改原数据
                    table_copy["table_path"] = table_paths[table_index]
                    results.append(table_copy)

    if len(results) > 0:
        with open(os.path.join(save_dir, results_json), "w") as f:
            json.dump(results, f, ensure_ascii=False, indent=4)

    


