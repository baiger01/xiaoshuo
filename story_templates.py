# story_templates.py
# -*- coding: utf-8 -*-
"""
故事走线模板管理
模板保存在 story_templates.json 文件中
"""
import os
import json

# 模板配置文件路径
TEMPLATES_FILE = "story_templates.json"

# 默认模板（首次使用时初始化）
DEFAULT_TEMPLATES = {
    "末世类": {
        "末世囤货文": "【待填写】末世囤货文的经典套路...",
        "丧尸危机": "【待填写】丧尸危机的经典套路...",
    },
    "年代类": {
        "穿越80年代": "【待填写】穿越80年代发家致富的经典套路...",
    },
    "重生类": {
        "重生复仇": "【待填写】重生复仇的经典套路...",
    },
    "系统流": {
        "任务系统": "【待填写】任务系统的经典套路...",
    },
}


def load_templates() -> dict:
    """加载模板配置"""
    if os.path.exists(TEMPLATES_FILE):
        try:
            with open(TEMPLATES_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    # 文件不存在或读取失败，返回默认模板并保存
    save_templates(DEFAULT_TEMPLATES)
    return DEFAULT_TEMPLATES.copy()


def save_templates(templates: dict):
    """保存模板配置"""
    try:
        with open(TEMPLATES_FILE, "w", encoding="utf-8") as f:
            json.dump(templates, f, ensure_ascii=False, indent=2)
    except Exception as e:
        print(f"保存模板失败: {e}")


def get_all_categories() -> list:
    """获取所有分类"""
    templates = load_templates()
    return list(templates.keys())


def get_templates_by_category(category: str) -> dict:
    """获取某分类下的所有模板"""
    templates = load_templates()
    return templates.get(category, {})


def get_template_content(category: str, template_name: str) -> str:
    """获取指定模板的内容"""
    templates = load_templates()
    return templates.get(category, {}).get(template_name, "")


def add_template(category: str, template_name: str, content: str) -> bool:
    """添加新模板"""
    templates = load_templates()
    if category not in templates:
        templates[category] = {}
    templates[category][template_name] = content
    save_templates(templates)
    return True


def delete_template(category: str, template_name: str) -> bool:
    """删除模板"""
    templates = load_templates()
    if category in templates and template_name in templates[category]:
        del templates[category][template_name]
        # 如果分类为空，删除分类
        if not templates[category]:
            del templates[category]
        save_templates(templates)
        return True
    return False


def add_category(category: str) -> bool:
    """添加新分类"""
    templates = load_templates()
    if category not in templates:
        templates[category] = {}
        save_templates(templates)
        return True
    return False
