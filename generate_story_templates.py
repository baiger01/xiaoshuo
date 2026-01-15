# generate_story_templates.py
# -*- coding: utf-8 -*-
"""
使用AI生成故事走线模板
运行方式: python generate_story_templates.py
"""
import json
import os
import time
from openai import OpenAI
from template_prompts import SYSTEM_PROMPT, ALL_TEMPLATE_PROMPTS, get_template_prompt

# ============ 配置区域 ============
API_KEY = "sk-8l1dp6Gbif3YaVs0bdeAwagttBL5Y0E3JrcfkDAtvUE6j6yJ"
BASE_URL = "https://api.agentify.top/v1"
MODEL_NAME = "meta-llama/llama-3.3-70b-instruct:free"
DELAY_SECONDS = 5  # 每次请求间隔秒数，避免429
MAX_RETRIES = 3    # 最大重试次数
# ==================================


def generate_template(client, category: str, template_name: str) -> str:
    """调用AI生成单个模板，带重试机制"""
    
    # 获取该模板的专属提示词
    user_prompt = get_template_prompt(category, template_name)
    if not user_prompt:
        print(f"    ⚠️ 未找到模板提示词配置")
        return f"【待填写】{template_name}的故事走线模板..."
    
    for attempt in range(MAX_RETRIES):
        try:
            response = client.chat.completions.create(
                model=MODEL_NAME,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": user_prompt}
                ],
                temperature=0.8,
                max_tokens=2500
            )
            content = response.choices[0].message.content
            if content:
                return content.strip()
            else:
                print(f"    ⚠️ API返回空内容，重试...")
                time.sleep(DELAY_SECONDS)
                continue
            
        except Exception as e:
            error_msg = str(e)
            if "429" in error_msg:
                wait_time = DELAY_SECONDS * (attempt + 2)
                print(f"    ⏳ 请求过快，等待 {wait_time} 秒后重试...")
                time.sleep(wait_time)
            else:
                print(f"    ❌ 错误: {e}")
                if attempt < MAX_RETRIES - 1:
                    print(f"    🔄 重试 {attempt + 2}/{MAX_RETRIES}...")
                    time.sleep(DELAY_SECONDS)
    
    return f"【待填写】{template_name}的故事走线模板..."


def main():
    print("=" * 60)
    print("  故事走线模板生成器")
    print("=" * 60)
    
    client = OpenAI(api_key=API_KEY, base_url=BASE_URL)
    
    # 加载现有模板（如果有）
    templates_file = "story_templates.json"
    if os.path.exists(templates_file):
        with open(templates_file, "r", encoding="utf-8") as f:
            templates = json.load(f)
        print(f"📂 已加载现有模板文件")
    else:
        templates = {}
        print(f"📂 将创建新的模板文件")
    
    # 统计总数
    total = sum(len(t) for t in ALL_TEMPLATE_PROMPTS.values())
    current = 0
    
    print(f"\n🚀 开始生成 {total} 个故事走线模板...")
    print(f"   每次请求间隔 {DELAY_SECONDS} 秒")
    print(f"   模型: {MODEL_NAME}")
    print("-" * 60)
    
    for category, category_templates in ALL_TEMPLATE_PROMPTS.items():
        if category not in templates:
            templates[category] = {}
        
        print(f"\n📁 【{category}】")
        
        for template_name in category_templates.keys():
            current += 1
            
            # 跳过已有内容的模板（不是待填写的）
            existing = templates.get(category, {}).get(template_name, "")
            if existing and not existing.startswith("【待填写】"):
                print(f"  ⏭️  [{current}/{total}] {template_name} (已存在，跳过)")
                continue
            
            print(f"  🔄 [{current}/{total}] 正在生成: {template_name}...")
            
            content = generate_template(client, category, template_name)
            templates[category][template_name] = content
            
            if content.startswith("【待填写】"):
                print(f"  ⚠️  {template_name} 生成失败")
            else:
                # 显示生成内容的前100字
                preview = content[:100].replace('\n', ' ')
                print(f"  ✅ {template_name} 完成 ({len(content)}字)")
                print(f"      预览: {preview}...")
            
            # 每生成一个就保存，防止中断丢失
            with open(templates_file, "w", encoding="utf-8") as f:
                json.dump(templates, f, ensure_ascii=False, indent=2)
            
            # 请求间隔
            time.sleep(DELAY_SECONDS)
    
    print("\n" + "=" * 60)
    print("  生成完成！")
    print("=" * 60)
    
    # 统计成功/失败
    success = 0
    failed = 0
    for cat_templates in templates.values():
        for content in cat_templates.values():
            if content.startswith("【待填写】"):
                failed += 1
            else:
                success += 1
    
    print(f"📊 统计:")
    print(f"   - 成功: {success} 个")
    print(f"   - 待填写: {failed} 个")
    print(f"   - 保存位置: {os.path.abspath(templates_file)}")


if __name__ == "__main__":
    main()
