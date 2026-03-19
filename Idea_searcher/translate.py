import os
from openai import OpenAI

api_key = os.environ.get("ACEMAP_API_KEY")
if not api_key:
    raise ValueError("ACEMAP_API_KEY 环境变量未设置，请先设置该环境变量")

client = OpenAI(
    base_url="https://api.acemap.cn/v1",
    api_key=api_key
)

GEN_MODEL = "qwen3:4b"


def translate_chinese_to_english(chinese_text: str) -> str:
    prompt = f"请将以下中文文本翻译成英文，只返回英文翻译，不要包含任何其他内容：\n{chinese_text}"
    
    resp = client.chat.completions.create(
        model=GEN_MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
        temperature=0.1,
    )
    
    if resp.choices and resp.choices[0].message:
        content = resp.choices[0].message.content
        if content:
            return content.strip()
    
    return ""


if __name__ == "__main__":
    chinese_text = "请用一段话解释扩散模型如何生成图像。"
    english_translation = translate_chinese_to_english(chinese_text)
    print(english_translation)

