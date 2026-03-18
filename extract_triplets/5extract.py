import os
import openai
import requests
import json

import time
import random
import pandas as pd
from dotenv import load_dotenv
from tqdm import tqdm
from concurrent.futures import ThreadPoolExecutor, as_completed
from openai import OpenAI
import re


load_dotenv()

client = OpenAI(
    api_key="sk-PU40tL1lGmzjmVUsrawTSvijLjNv3is2PPpzXx0aO2FlclgJ",
    base_url="https://api2.aigcbest.top/v1"
)
# model_name = 'gpt-3.5-turbo'
# model_name = 'gpt-4-turbo'
model_name = 'gpt-4o-mini'
# model_name = 'gpt-o1'
# model_name = 'gpt-4o'

"""client = OpenAI(
    api_key="sk-70063fa4a07741998717983c59e2e0b5",
    base_url="https://api.deepseek.com/v1"
)


#model_name = "deepseek-reasoner"
model_name = "deepseek-chat"
"""
_call_count = 0


def get_completion(prompt, model=model_name):
    system_message = (
        "You are an expert in the field of geology. "
        "Please help me extract entities and relationships "
        "from relevant literature to assist in building a "
        "knowledge graph for the field of geology."
    )
    messages = [
        {"role": "system", "content": system_message},
        {"role": "user", "content": prompt}
    ]
    response = client.chat.completions.create(
                messages=messages,
                model=model,  # 调用的模型
                stream=False
            )
    
    return response.choices[0].message.content


def read_csv_to_list(file_path):
    """读取CSV文件（跳过表头）并返回内容列表。"""
    data_list = []
    try:
        with open(file_path, mode='r', encoding='utf-8') as csvfile:
            # 跳过表头
            next(csvfile)
            for row in csvfile:
                # 去除行尾的换行符和两端的空白
                cleaned_row = row.strip()
                if cleaned_row:  # 确保不是空行
                    data_list.append(cleaned_row)
    except FileNotFoundError:
        pass
    except Exception:
        pass
    return data_list


# CSV 文件列表
csv_files = [
    '关系本体.csv',
    '关系属性.csv',
    '数据本体.csv',
    '数据属性.csv'
]

# 存储所有数据的字典
all_data = {}

# 读取每个文件
for file in csv_files:
    # 从文件名中提取列表名称（去除.csv后缀）
    list_name = os.path.splitext(file)[0]
    all_data[list_name] = read_csv_to_list(os.path.join("/home/jihuawei/storage/三元组抽取/三元组抽取7.28", file))


def get_relations_dict(paragraph: str, all_data: dict, max_retries: int = 5, retry_delay: int = 0.01):
    
    relations = []  # Initialize relations list inside the function
    global _call_count
    _call_count = 0  # Reset counter for each new paragraph call

    # 从 all_data 字典获取关系本体和关系属性列表
    relation_entities_list = all_data.get('关系本体', [])
    relation_attributes_list = all_data.get('关系属性', [])

    if not relation_entities_list or not relation_attributes_list:
        return relations  # Return empty list

    relation_attributes_str = ", ".join([f"'{attr}'" 
                                         for attr in relation_attributes_list])
    relation_entities_str = ", ".join([f"'{entity}'" 
                                       for entity in relation_entities_list])

    # --- Prompt ---

    prompt = f"""As a geology expert, please carefully read the following geological literature paragraph:
        \"\"\"
        {paragraph}
        \"\"\"

Your task is to extract **explicit relationships** between geological entities from it. Please organize the extracted information into a triplet (list) format: `[Geological Entity 1, Relationship Attribute, Geological Entity 2]`.

**Key Requirements:**

1.  **The relationship attribute must come from the following predefined list:** {relation_attributes_str}. Please select the most appropriate relationship to describe the connection between the two entities.

2.  The two extracted **geological entities** should be related to the following **relational ontology concepts:** {relation_entities_str}. For example, identify relationships between entities such as basins, depressions, strata, structural belts, etc.

3.  **Geological Entity 1** and **Geological Entity 2** should be the names of specific geological objects explicitly mentioned in the text (e.g., 'Junggar Basin', 'Mahu Depression', 'Permian', 'Carboniferous').

4.  Focus on the **structural, spatial, temporal, or genetic** connections between entities.

5.  **CRITICAL REQUIREMENT - Geological Relevance:** All extracted relationship triplets must be **strongly related to geology** and conform to common sense understanding of "geology". Only extract relationships that are directly relevant to:
    - Geological formations, basins, and structural relationships
    - Stratigraphic and chronological connections
    - Spatial distribution of geological units
    - Tectonic and structural associations
    - Sedimentary and depositional relationships
    - Rock unit contacts and boundaries
    - Hydrocarbon system components and their relationships
    - Geological process interactions
    - Any other core geological relationship concepts
    
    **Do NOT extract** relationships related to general engineering projects, economic activities, administrative divisions, meteorological phenomena, or other non-geological fields, even if they appear in a geological literature context.

**Output Format:**

-   If relationship triplets are successfully extracted, please return them as a **list in JSON format**. Each inner list represents a relationship triplet. Example: `[["Entity A", "Relationship Attribute X", "Entity B"], ["Entity C", "Relationship Attribute Y", "Entity D"]]`

-   If **no** data triplets meeting the above requirements are found in the paragraph, please return an empty list `[]`.

-   **Important:** If you determine the paragraph is **completely irrelevant, meaningless text, or unprocessable junk information**, please do **not** return a list, but return the string: `"trash"` directly.

**Examples:**

-   Input: "The Junggar Basin contains the Mahu Depression, which is located in the northwest part of the basin." -> Output: `[["Junggar Basin", "contains", "Mahu Depression"], ["Mahu Depression", "located in", "northwest part of the basin"]]`

-   Input: "The study area developed Carboniferous and Permian strata." (No explicit relationship) -> Output: `[]`

-   Input: "The geological structure is complex." (No specific entities or relationships) -> Output: `[]`

-   Input: "The mining company invested 5 million in the project." (Economic relationship, not geological) -> Output: `[]`

-   Input: "This is a test sentence." -> Output: `"trash"`

-   Input: "asdfqwer asdfqewr" -> Output: `"trash"`
"""
    # --- End Prompt ---
    response_content = None
    extracted_relations = None

    for attempt in range(max_retries):
        json_string = None  # Initialize json_string for each attempt
        try:
            response_content = get_completion(prompt)

            if not response_content:
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    continue
                else:
                    return relations  # Return empty list

            cleaned_response = response_content.strip().strip('`').strip()
            if cleaned_response.startswith("json"):
                cleaned_response = cleaned_response[4:].strip()

            # --- Robust JSON String Extraction ---
            start_index = -1
            end_index = -1

            # Case 1: Starts with [ and ends with ]
            if cleaned_response.startswith('[') and cleaned_response.endswith(']'):
                start_index = 0
                end_index = len(cleaned_response) - 1
            # Case 2: Starts with " and ends with " (likely "trash")
            elif cleaned_response.startswith('"') and cleaned_response.endswith('"'):
                start_index = 0
                end_index = len(cleaned_response) - 1
            # Fallback: Find first '[' or '"' and last ']' or '"'
            else:
                first_bracket = cleaned_response.find('[')
                first_quote = cleaned_response.find('"')
                if first_bracket != -1 and (first_quote == -1 or first_bracket < first_quote):
                    start_index = first_bracket
                elif first_quote != -1:
                    start_index = first_quote

                last_bracket = cleaned_response.rfind(']')
                last_quote = cleaned_response.rfind('"')
                if last_bracket != -1 and (last_quote == -1 or last_bracket > last_quote):
                    end_index = last_bracket
                elif last_quote != -1:
                    end_index = last_quote

            if start_index != -1 and end_index != -1 and end_index >= start_index:
                json_string = cleaned_response[start_index:end_index + 1]
            else:
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    continue
                else:
                    return relations  # Return empty list

            # 1. Check for "trash" marker (before full JSON parsing)
            if json_string == '"trash"':
                return relations  # Return empty list

            # 2. Attempt to parse the extracted string as JSON
            try:
                parsed_output = json.loads(json_string)
            except json.JSONDecodeError as json_err:
                extracted_relations = None
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    continue
                else:
                    return relations  # Return empty list

            # 3. Validate the parsed output structure
            # Check again if the parsed output itself is the string "trash"
            if isinstance(parsed_output, str) and parsed_output == "trash":
                return relations  # Return empty list

            # Check if it's a list (expected format for relations)
            if isinstance(parsed_output, list):
                extracted_relations = parsed_output
                break  # Success, exit retry loop
            else:
                extracted_relations = None
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                else:
                    return relations  # Return empty list

        except Exception as e:
            extracted_relations = None
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
            else:
                return relations  # Return empty list

    # Process valid extracted relations if any
    if extracted_relations is not None:
        valid_relations_found = 0
        for triple in extracted_relations:
            if isinstance(triple, list) and len(triple) == 3 and all(isinstance(s, str) for s in triple):
                # Basic validation passed, add to results
                relations.append(triple)
                valid_relations_found += 1

    return relations


def get_data_dict(paragraph: str, all_data: dict, max_retries: int = 5, retry_delay: int = 0.01):
    # --- 在函数内部初始化 data 列表 ---
    data = []
    global _call_count  # Access the global counter
    _call_count = 0  # Reset counter for each new paragraph call
    
    # 从 all_data 字典获取数据本体和数据属性列表
    data_entities_list = all_data.get('数据本体', [])
    data_attributes_list = all_data.get('数据属性', [])
    
    if not data_entities_list or not data_attributes_list:
        return data  # 返回空列表
    
    data_attributes_str = ", ".join([f"'{attr}'" for attr in data_attributes_list])
    data_entities_str = ", ".join([f"'{entity}'" for entity in data_entities_list])
    
    # --- Prompt (修改版本，添加地质学强相关性要求) ---
    prompt = f"""As a geology expert, please carefully read the following geological literature paragraph:

\"\"\"
{paragraph}
\"\"\"

Your task is to extract **specific, quantified data points** and the geological entities associated with these data points. Please organize the extracted information into a triplet (list) format: `[Geological Entity Name, Data Attribute, Data Value]`.

**Key Requirements:**

1.  **The data attribute must come from the following list:** {data_attributes_str}. Please select the most appropriate attribute to describe the data.

2.  The extracted data should be related to the following **data ontology concepts:** {data_entities_str}. For example, extract specific numerical values related to TOC content, maturity (Ro), stratum thickness, geological age/absolute age, area, etc.

3.  **Geological Entity Name** should be the specific object possessing the data attribute (e.g., a specific stratum name, basin name, sample name, etc.).

4.  **Data Value** should be the specific numerical value and unit appearing in the text (e.g., "5%", "200 meters", "250 million years ago", "0.8%", "560,000 square kilometers").

5.  **CRITICAL REQUIREMENT - Geological Relevance:** All extracted triplets must be **strongly related to geology** and conform to common sense understanding of "geology". Only extract data that is directly relevant to:
    - Rock formations, strata, and geological structures
    - Geological processes and phenomena
    - Mineral and fossil content
    - Geological time periods and dating
    - Geochemical and geophysical properties
    - Sedimentary, igneous, and metamorphic processes
    - Hydrocarbon exploration and reservoir characteristics
    - Any other core geological concepts
    
    **Do NOT extract** data related to general engineering, meteorology, biology (unless fossil-related), economics, or other non-geological fields, even if they appear in a geological context.

**Output Format:**

-   If data triplets are successfully extracted, please return them as a **list in JSON format**. Each inner list represents a triplet. Example: `[["Entity 1", "Data Attribute 1", "Value 1"], ["Entity 2", "Data Attribute 2", "Value 2"]]`

-   If **no** data triplets meeting the above requirements are found in the paragraph, please return an empty list `[]`.

-   **Important:** If you determine the paragraph is **completely irrelevant, meaningless text, or unprocessable junk information**, please do **not** return a list, but return the string: `"trash"` directly.

**Examples:**

-   Input: "The TOC content of the Qingshankou Formation is 5%, and its thickness is 200 meters." -> Output: `[["Qingshankou Formation", "hasTOC", "5%"], ["Qingshankou Formation", "has thickness of", "200 meters"]]`

-   Input: "The Ro of sample X is 0.8%." -> Output: `[["Sample X", "hasVitriniteReflectance", "0.8%"]]`

-   Input: "The weather is nice today." -> Output: `"trash"`

-   Input: "The construction cost was 5 million dollars." -> Output: `[]` (economic data, not geological)

-   Input: "sdflkj sdflkjsdflkj" -> Output: `"trash"`

-   Input: "A geological description but without specific data points." -> Output: `[]`
"""
    # --- End Prompt ---
    
    response_content = None
    extracted_triples = None
    
    for attempt in range(max_retries):
        json_string = None  # 初始化 json_string
        
        try:
            response_content = get_completion(prompt)
            
            if not response_content:  # 处理空响应
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    continue  # 进入下一次重试
                else:
                    return data  # 返回空列表
            
            cleaned_response = response_content.strip()
            
            # 清理 Markdown 标记并提取 JSON 字符串 (与之前相同)
            start_index = -1
            end_index = -1
            
            first_bracket = cleaned_response.find('[')
            first_quote = cleaned_response.find('"')
            
            if first_bracket != -1 and (first_quote == -1 or first_bracket < first_quote):
                start_index = first_bracket
            elif first_quote != -1:
                start_index = first_quote
            else:
                if attempt < max_retries - 1:
                    continue
                else:
                    return data  # 返回空列表
            
            last_bracket = cleaned_response.rfind(']')
            last_quote = cleaned_response.rfind('"')
            
            if last_bracket != -1 and (last_quote == -1 or last_bracket > last_quote):
                end_index = last_bracket
            elif last_quote != -1 and start_index != last_quote:
                end_index = last_quote
            elif start_index != -1 and start_index == last_quote:
                end_index = last_quote
            else:
                if attempt < max_retries - 1:
                    continue
                else:
                    return data  # 返回空列表
            
            if start_index != -1 and end_index != -1 and end_index >= start_index:
                json_string = cleaned_response[start_index:end_index + 1]
            else:
                if attempt < max_retries - 1:
                    continue
                else:
                    return data  # 返回空列表
            
            # 1. 检查是否标记为垃圾信息
            try:
                if json_string == '"trash"':
                    return data  # 返回空列表
                
                potential_trash = json.loads(json_string)
                if potential_trash == "trash":
                    return data  # 返回空列表
            except json.JSONDecodeError:
                pass
            except Exception as e:
                pass
            
            # 2. 尝试将提取出的 json_string 解析为三元组列表
            extracted_triples = json.loads(json_string)
            
            # 3. 检查解析结果是否为列表
            if isinstance(extracted_triples, list):
                break  # 成功获取列表，跳出重试循环
            else:
                extracted_triples = None
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                else:
                    return data  # 返回空列表
        
        except json.JSONDecodeError:
            extracted_triples = None
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
            else:
                return data  # 返回空列表
                
        except Exception as e:
            extracted_triples = None
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
            else:
                return data  # 返回空列表
    
    # 如果成功获取并解析了列表 (extracted_triples)
    if extracted_triples is not None:
        valid_triples_found = 0
        
        # --- 将验证通过的三元组添加到函数内部的 data 列表 ---
        for triple in extracted_triples:
            if isinstance(triple, list) and len(triple) == 3 and all(isinstance(s, str) for s in triple):
                subject, predicate, obj = triple
                # 注意：这里不再检查 triple 是否已存在，因为 data 是本次调用新建的列表
                data.append(triple)
                valid_triples_found += 1
    
    return data


def get_relation_entity(relations, paragraph, all_data, max_retries=5, retry_delay=0.01):
    """
    为关系三元组中的实体找到对应的关系本体类别
    
    Args:
        relations: 关系三元组列表，格式为 [[实体1, 关系, 实体2], ...]
        paragraph: 原文段落
        all_data: 包含关系本体等信息的字典
        max_retries: 最大重试次数
        retry_delay: 重试延迟时间
    
    Returns:
        dict: 实体到本体类别的映射字典，格式为 {实体名: 本体类别}
    """
    
    entity_to_ontology = {}  # 存储实体到本体的映射
    
    # 从 all_data 字典获取关系本体列表
    relation_entities_list = all_data.get('关系本体', [])
    
    if not relation_entities_list:
        return entity_to_ontology
    
    # 收集所有唯一的实体
    unique_entities = set()
    for relation in relations:
        if len(relation) >= 3:
            unique_entities.add(relation[0])  # 实体1
            unique_entities.add(relation[2])  # 实体2
    
    unique_entities_list = list(unique_entities)
    
    # 如果没有实体，直接返回空字典
    if not unique_entities_list:
        return entity_to_ontology
    
    # 构建实体列表和本体列表的字符串
    entities_str = ", ".join([f"'{entity}'" for entity in unique_entities_list])
    ontologies_str = ", ".join([f"'{ontology}'" for ontology in relation_entities_list])
    
    # 构建提示词
    prompt = f"""As a geology expert, please carefully read the following geological literature paragraph:
\"\"\"{paragraph}\"\"\"

Based on the content of this paragraph, please map each entity in the following entity list to the most appropriate ontology category.

**Entity List:** [{entities_str}]

**Reference Ontology Category List:** [{ontologies_str}]

Your task is to select the most appropriate ontology category for each entity and return the mapping relationship in JSON dictionary format.

**Key Requirements:**

1. **Prioritize selection from the reference ontology category list**, but if there is no suitable category in the list, you can create more accurate ontology categories based on the paragraph content and geological knowledge
2. Please classify based on the context, geological meaning, spatial scale, temporal attributes, and other characteristics of entities in the original paragraph
3. Each entity must be mapped to one ontology category
4. The ontology category should accurately reflect the geological nature of the entity and its role in the paragraph

**Output Format:**

- Please return in JSON dictionary format, with entity names as keys and corresponding ontology categories as values
- Example format: {{"Entity1": "Ontology Category1", "Entity2": "Ontology Category2"}}
- **Important:** If an entity has no clear geological meaning in the paragraph or is meaningless text, please return "Unknown"

**Examples:**

- Original text: "The Ordos Basin is located in northern China and contains Permian strata"
- Entities: ["Ordos Basin", "China", "Permian"]
- Output: {{"Ordos Basin": "Basin Name", "China": "Geographic Location", "Permian": "Stratigraphic Name"}}

- Original text: "The study area has abundant oil reserves with an average porosity of 15%"
- Entities: ["study area", "oil", "porosity"]
- Output: {{"study area": "Research Object", "oil": "Mineral Resource", "porosity": "Rock Physical Property"}}
"""
    
    response_content = None
    
    for attempt in range(max_retries):
        json_string = None
        try:
            response_content = get_completion(prompt)
            
            if not response_content:
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    continue
                else:
                    return entity_to_ontology
            
            # 清理响应内容，提取JSON字符串
            cleaned_response = response_content.strip().strip('`').strip()
            if cleaned_response.startswith("json"):
                cleaned_response = cleaned_response[4:].strip()
            
            # 查找JSON字符串的开始和结束位置
            start_index = cleaned_response.find('{')
            end_index = cleaned_response.rfind('}')
            
            if start_index != -1 and end_index != -1 and end_index >= start_index:
                json_string = cleaned_response[start_index:end_index + 1]
            else:
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    continue
                else:
                    return entity_to_ontology
            
            # 尝试解析JSON
            try:
                parsed_mapping = json.loads(json_string)
            except json.JSONDecodeError as json_err:
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    continue
                else:
                    return entity_to_ontology
            
            # 验证解析结果是否为字典
            if isinstance(parsed_mapping, dict):
                # 直接使用模型返回的映射，不再强制验证是否在预定义列表中
                entity_to_ontology = parsed_mapping
                break  # 成功获取映射，跳出重试循环
            else:
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                else:
                    return entity_to_ontology
                    
        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
            else:
                return entity_to_ontology
    
    return entity_to_ontology


def get_data_entity(data_triples, paragraph, all_data, max_retries=5, retry_delay=0.01):
    """
    为数据三元组中的实体和数据值找到对应的数据本体类别
    
    Args:
        data_triples: 数据三元组列表，格式为 [[实体, 数据属性, 数据值], ...]
        paragraph: 原文段落
        all_data: 包含数据本体等信息的字典
        max_retries: 最大重试次数
        retry_delay: 重试延迟时间
    
    Returns:
        dict: 实体和数据值到本体类别的映射字典，格式为 {实体名/数据值: 本体类别}
    """
    
    entity_to_ontology = {}  # 存储实体和数据值到本体的映射
    
    # 从 all_data 字典获取数据本体列表
    data_entities_list = all_data.get('数据本体', [])
    
    if not data_entities_list:
        return entity_to_ontology
    
    # 收集所有唯一的实体和数据值
    unique_entities = set()
    unique_data_values = set()
    for data_triple in data_triples:
        if len(data_triple) >= 3:
            unique_entities.add(data_triple[0])  # 实体
            unique_data_values.add(data_triple[2])  # 数据值
    
    # 合并实体和数据值
    all_items = list(unique_entities) + list(unique_data_values)
    
    # 如果没有项目，直接返回空字典
    if not all_items:
        return entity_to_ontology
    
    # 构建项目列表和本体列表的字符串
    items_str = ", ".join([f"'{item}'" for item in all_items])
    ontologies_str = ", ".join([f"'{ontology}'" for ontology in data_entities_list])
    
    # 构建提示词
    prompt = f"""As a geology expert, please carefully read the following geological literature paragraph:
\"\"\"{paragraph}\"\"\"

Based on the content of this paragraph, please map each item in the following list to the most appropriate data ontology category. The list contains both geological entities and data values from data triplets.

**Items List (Entities and Data Values):** [{items_str}]

**Reference Data Ontology Category List:** [{ontologies_str}]

Your task is to select the most appropriate data ontology category for each item and return the mapping relationship in JSON dictionary format.

**Key Requirements:**

1. **Prioritize selection from the reference data ontology category list**, but if there is no suitable category in the list, you can create more accurate ontology categories based on the paragraph content and geological knowledge
2. For geological entities (like basin names, formation names), classify based on their geological nature
3. For data values (like measurements, percentages, ratios), classify based on the type of data they represent
4. Each item must be mapped to one data ontology category
5. The ontology category should accurately reflect the nature of the item in geological data context

**Output Format:**

- Please return in JSON dictionary format, with item names as keys and corresponding ontology categories as values
- Example format: {{"Item1": "Data Ontology Category1", "Item2": "Data Ontology Category2"}}
- **Important:** If an item has no clear geological meaning in the paragraph or is meaningless text, please return "Unknown"

**Examples:**

- Original text: "The Ordos Basin has a thickness ranging from 300 to 1000 meters, and the Chang 7 Member oil shale contains 0.33 Sr/Ba ratio"
- Items: ["Ordos Basin", "300~1000m", "Chang 7 Member oil shale", "0.33 Sr/Ba"]
- Output: {{"Ordos Basin": "Basin", "300~1000m": "Thickness Data", "Chang 7 Member oil shale": "Rock Formation", "0.33 Sr/Ba": "Geochemical Ratio"}}

- Original text: "The sample shows TOC content of 5% and vitrinite reflectance of 0.8%"
- Items: ["sample", "5%", "0.8%"]
- Output: {{"sample": "Geological Sample", "5%": "TOC Content", "0.8%": "Vitrinite Reflectance"}}
"""
    
    response_content = None
    
    for attempt in range(max_retries):
        json_string = None
        try:
            response_content = get_completion(prompt)
            
            if not response_content:
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    continue
                else:
                    return entity_to_ontology
            
            # 清理响应内容，提取JSON字符串
            cleaned_response = response_content.strip().strip('`').strip()
            if cleaned_response.startswith("json"):
                cleaned_response = cleaned_response[4:].strip()
            
            # 查找JSON字符串的开始和结束位置
            start_index = cleaned_response.find('{')
            end_index = cleaned_response.rfind('}')
            
            if start_index != -1 and end_index != -1 and end_index >= start_index:
                json_string = cleaned_response[start_index:end_index + 1]
            else:
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    continue
                else:
                    return entity_to_ontology
            
            # 尝试解析JSON
            try:
                parsed_mapping = json.loads(json_string)
            except json.JSONDecodeError as json_err:
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                    continue
                else:
                    return entity_to_ontology
            
            # 验证解析结果是否为字典
            if isinstance(parsed_mapping, dict):
                # 直接使用模型返回的映射，不再强制验证是否在预定义列表中
                entity_to_ontology = parsed_mapping
                break  # 成功获取映射，跳出重试循环
            else:
                if attempt < max_retries - 1:
                    time.sleep(retry_delay)
                else:
                    return entity_to_ontology
                    
        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(retry_delay)
            else:
                return entity_to_ontology
    
    return entity_to_ontology


from typing import List


def classify_triples(triples: List[List[str]], all_data: dict) -> List[str]:
    """
    将每个三元组的主体和数值依据 all_data 中的本体和属性列表进行归类。
    
    """
    data_entities_list = all_data.get('数据本体', [])
    data_attributes_list = all_data.get('数据属性', [])

    classifications: List[str] = []

    for subject, predicate, value in triples:
        # 1. 实体归类
        subject_class = 'Unknown'
        for cls in data_entities_list:
            if cls in subject:
                subject_class = cls
                break
        classifications.append(f"{subject}:{subject_class}")

        # 2. 数值归类（通过属性 predicate 匹配）
        value_class = 'Unknown'
        for attr in data_attributes_list:
            if attr in predicate:
                value_class = attr
                break
        classifications.append(f"{value}:{value_class}")

    return classifications


def process_triple(paragraph_list: list, all_data: dict):
    paragraph_dict_list = []
    for paragraph in paragraph_list:
        data = get_data_dict(paragraph, all_data)
        relations = get_relations_dict(paragraph, all_data)
        
        # 如果没有关系三元组和数据三元组，跳过
        if len(relations) == 0 and len(data) == 0:
            continue
        
        # 处理关系三元组
        enhanced_relations = []
        if len(relations) > 0:
            relation_entity = get_relation_entity(relations, paragraph, all_data)
            
            # 组合关系三元组和实体本体，形成5元组
            for relation in relations:
                if len(relation) == 3:
                    entity1, relationship, entity2 = relation[0], relation[1], relation[2]
                    
                    # 检查实体是否在字典中存在
                    if entity1 not in relation_entity or entity2 not in relation_entity:
                        continue
                    
                    # 从字典中获取实体对应的本体
                    ontology1 = relation_entity[entity1]
                    ontology2 = relation_entity[entity2]
                    
                    # 如果任何一个实体的本体是"Unknown"，就跳过这个三元组
                    if ontology1 == "Unknown" or ontology2 == "Unknown":
                        continue
                    
                    # 构建5元组：[实体1, 本体1, 关系, 实体2, 本体2]
                    enhanced_relation = [entity1, ontology1, relationship, entity2, ontology2]
                    enhanced_relations.append(enhanced_relation)
        
        # 处理数据三元组
        enhanced_data = []
        if len(data) > 0:
            data_entity = get_data_entity(data, paragraph, all_data)
            
            # 组合数据三元组和实体本体，形成5元组
            for data_triple in data:
                if len(data_triple) == 3:
                    entity, data_attribute, data_value = data_triple[0], data_triple[1], data_triple[2]
                    
                    # 检查实体和数据值是否在字典中存在
                    if entity not in data_entity or data_value not in data_entity:
                        continue
                    
                    # 从字典中获取实体和数据值对应的本体
                    entity_ontology = data_entity[entity]
                    data_value_ontology = data_entity[data_value]
                    
                    # 如果实体或数据值的本体是"Unknown"，就跳过这个三元组
                    if entity_ontology == "Unknown" or data_value_ontology == "Unknown":
                        continue
                    
                    # 构建5元组：[实体, 实体本体, 数据属性, 数据值, 数据值本体]
                    enhanced_data_triple = [entity, entity_ontology, data_attribute, data_value, data_value_ontology]
                    enhanced_data.append(enhanced_data_triple)
        
        # 如果没有有效的增强关系和数据，跳过这个段落
        if len(enhanced_relations) == 0 and len(enhanced_data) == 0:
            continue
        
        paragraph_dict = {
            "paragraph": paragraph,
            "relations": enhanced_relations,  # 关系5元组
            "data": enhanced_data,  # 数据5元组
        }
        paragraph_dict_list.append(paragraph_dict)
    
    return paragraph_dict_list


def process_document(subdir: str, all_data: dict, output_dir: str):
    """
    Processes a single document subdir: reads markdown, extracts triples,
    and saves the result to a JSON file.
    """
    paper_name = os.path.basename(subdir)
    json_filename = os.path.join(output_dir, f"{paper_name}.json")

    if os.path.exists(json_filename):
        return f"Skipped: {paper_name}.json already exists."

    try:
        start_time = time.time()

        paragraph_ls = []
        for root, _, files in os.walk(subdir):
            md_files = [file for file in files if file.lower().endswith(".md")]
            for md_file in md_files:
                md_path = os.path.join(root, md_file)
                with open(md_path, "r", encoding="utf-8") as f:
                    paragraph_ls.extend(f.readlines())

        p = []
        for x in paragraph_ls:
            if "# References" in x or "References" in x:
                break
            p.append(x)

        p = [x.strip() for x in p if len(x.strip()) > 100]
        p = [x for x in p if (x and x[0] not in "#!［[\\" and
                              x.count('\u3000') <= 3 and '感谢' not in x)]

        if not p:
            return f"Skipped: No processable content found in {paper_name}."

        extracted_triples = process_triple(p, all_data)
        
        total_relations = sum(len(item.get('relations', [])) for item in extracted_triples)
        total_data = sum(len(item.get('data', [])) for item in extracted_triples)
        triple_num = total_relations + total_data

        # Filter out empty results
        if triple_num == 0:
            return f"Skipped: No triples extracted from {paper_name}."

        end_time = time.time()
        time_cost = end_time - start_time

        extracted_triples_info = {
            "subdir": subdir,
            "paragraph_num": len(p),
            "triple_num": triple_num,
            "time_cost": f"{time_cost:.2f}s",
            "extracted_triples": extracted_triples
        }

        with open(json_filename, "w", encoding="utf-8") as f:
            json.dump(extracted_triples_info, f, ensure_ascii=False, indent=4)

        return f"Success: Processed {paper_name}."
    except Exception as e:
        return f"Error: Failed to process {paper_name}. Reason: {e}"


def main():
    """
    Main function to run the extraction process in parallel.
    """
    # Load ontology and attribute data from the global `all_data` dictionary
    for name, data in all_data.items():
        if not data:
            pass

    parsed_dir = "./文献/解析后文献资料"
    output_dir = "./三元组"
    os.makedirs(output_dir, exist_ok=True)

    if not os.path.isdir(parsed_dir):
        return

    # Get all subdirectories (documents) to be processed
    all_subdirs = [os.path.join(parsed_dir, d) for d in os.listdir(parsed_dir)
                   if os.path.isdir(os.path.join(parsed_dir, d))]

    # Filter out documents that have already been processed
    subdirs_to_process = [
        subdir for subdir in all_subdirs
        if not os.path.exists(os.path.join(
            output_dir, f"{os.path.basename(subdir)}.json"
        ))
    ]

    if not subdirs_to_process:
        return

    # Number of parallel workers. Adjust based on your API rate limits.
    MAX_WORKERS = 10

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        # Submit all tasks to the executor
        future_to_subdir = {
            executor.submit(process_document, subdir, all_data, output_dir): subdir
            for subdir in subdirs_to_process
        }

        # Use tqdm for progress tracking
        for future in tqdm(
            as_completed(future_to_subdir),
            total=len(subdirs_to_process),
            desc="Processing documents"
        ):
            try:
                result = future.result()
            except Exception as exc:
                subdir_name = os.path.basename(future_to_subdir[future])


if __name__ == "__main__":
    main()


