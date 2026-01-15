# consistency_checker.py
# -*- coding: utf-8 -*-
from llm_adapters import create_llm_adapter

# ============== 契约验收式评审提示词（增强版） ==============
CONTRACT_REVIEW_PROMPT = """\
你是一位专业的网文编辑，请对照"章节契约"逐项验收本章内容。

【章节契约（来自目录）】
{chapter_contract}

【参考信息】
- 小说设定：
{novel_setting}

- 角色状态：
{character_state}

- 前文摘要：
{global_summary}

- 未解决冲突/剧情要点：
{plot_arcs}

【本章正文】
{chapter_text}

请按以下格式逐项验收：

## A. 契约完成度（每项0-2分）
1. 核心作用是否完成：[0/1/2] - [证据或缺失原因]
2. 悬念密度是否匹配：[0/1/2] - [证据或缺失原因]
3. 伏笔操作是否落地：[0/1/2] - [证据或缺失原因]
4. 认知颠覆是否达标：[0/1/2] - [证据或缺失原因]
5. 章节简述内容是否体现：[0/1/2] - [证据或缺失原因]

## B. 一致性检查
- 人设一致性：[通过/问题：xxx]
- 世界观一致性：[通过/问题：xxx]
- 前文衔接：[通过/问题：xxx]

## C. 修复建议（如总分≥8且无一致性问题，输出"无需修复"）
- 轻修复（补1-3段）：[具体建议，说明补什么、放哪里]
- 或 重写结尾（更强钩子）：[20-80字的结尾建议]

## D. 总评
- 总分：[X/10]
- 结论：[通过/需轻修复/需重写]
"""

# ============== 简化版提示词（兼容旧版调用） ==============
CONSISTENCY_PROMPT = """\
请检查下面的小说设定与最新章节是否存在明显冲突或不一致之处，如有请列出：
- 小说设定：
{novel_setting}

- 角色状态（可能包含重要信息）：
{character_state}

- 前文摘要：
{global_summary}

- 已记录的未解决冲突或剧情要点：
{plot_arcs}

- 最新章节内容：
{chapter_text}

如果存在冲突或不一致，请说明；如果在未解决冲突中有被忽略或需要推进的地方，也请提及；否则请返回"无明显冲突"。
"""

def check_consistency(
    novel_setting: str,
    character_state: str,
    global_summary: str,
    chapter_text: str,
    api_key: str,
    base_url: str,
    model_name: str,
    temperature: float = 0.3,
    plot_arcs: str = "",
    interface_format: str = "OpenAI",
    max_tokens: int = 2048,
    timeout: int = 600,
    chapter_info: dict = None  # 新增：章节契约信息
) -> str:
    """
    调用模型做一致性检查。
    如果提供了 chapter_info，使用契约验收式评审；否则使用简化版。
    """
    if chapter_info:
        # 构建章节契约文本
        chapter_contract = f"""
- 章节：第{chapter_info.get('chapter_number', '?')}章《{chapter_info.get('title', '?')}》
- 本章定位：{chapter_info.get('chapter_role', '未指定')}
- 核心作用：{chapter_info.get('chapter_purpose', '未指定')}
- 悬念密度：{chapter_info.get('suspense_level', '未指定')}
- 伏笔操作：{chapter_info.get('foreshadowing', '未指定')}
- 认知颠覆：{chapter_info.get('plot_twist_level', '未指定')}
- 本章简述：{chapter_info.get('chapter_summary', '未指定')}
"""
        prompt = CONTRACT_REVIEW_PROMPT.format(
            chapter_contract=chapter_contract,
            novel_setting=novel_setting,
            character_state=character_state,
            global_summary=global_summary,
            plot_arcs=plot_arcs,
            chapter_text=chapter_text
        )
    else:
        # 兼容旧版调用
        prompt = CONSISTENCY_PROMPT.format(
            novel_setting=novel_setting,
            character_state=character_state,
            global_summary=global_summary,
            plot_arcs=plot_arcs,
            chapter_text=chapter_text
        )

    llm_adapter = create_llm_adapter(
        interface_format=interface_format,
        base_url=base_url,
        model_name=model_name,
        api_key=api_key,
        temperature=temperature,
        max_tokens=max_tokens,
        timeout=timeout
    )

    print("\n[ConsistencyChecker] 开始评审...")

    response = llm_adapter.invoke(prompt)
    if not response:
        return "审校Agent无回复"

    print("[ConsistencyChecker] 评审完成")

    return response


# ============== 智能修改功能 ==============
SMART_FIX_PROMPT = """\
请根据评审结果，对当前章节进行针对性修改。

【评审结果】
{consistency_issues}

【参考信息】
- 小说设定：
{novel_setting}

- 角色状态：
{character_state}

- 前文摘要：
{global_summary}

- 剧情要点：
{plot_arcs}

【需要修改的章节】
{chapter_text}

【修改要求】
1. 针对评审结果中指出的每个问题进行修正
2. 保持原文的核心情节和写作风格
3. 确保修改后与设定、角色状态、前文保持一致
4. 保持字数基本不变（允许±10%浮动）
5. 直接输出修改后的完整章节内容，不要添加任何说明

请输出修改后的完整章节内容：
"""

def smart_fix_chapter(
    novel_setting: str,
    character_state: str,
    global_summary: str,
    chapter_text: str,
    api_key: str,
    base_url: str,
    model_name: str,
    temperature: float = 0.5,
    plot_arcs: str = "",
    interface_format: str = "OpenAI",
    max_tokens: int = 4096,
    timeout: int = 600,
    consistency_issues: str = None,
    chapter_info: dict = None
) -> str:
    """
    智能修改章节内容，根据评审结果进行针对性修正
    """
    # 如果没有提供评审结果，先进行检查
    if not consistency_issues:
        print("[SmartFix] 未提供评审结果，先进行检查...")
        consistency_issues = check_consistency(
            novel_setting=novel_setting,
            character_state=character_state,
            global_summary=global_summary,
            chapter_text=chapter_text,
            api_key=api_key,
            base_url=base_url,
            model_name=model_name,
            temperature=0.3,
            plot_arcs=plot_arcs,
            interface_format=interface_format,
            max_tokens=max_tokens,
            timeout=timeout,
            chapter_info=chapter_info
        )
        print(f"[SmartFix] 评审结果：{consistency_issues[:200]}...")

    # 如果没有发现问题，直接返回原文
    if "无明显冲突" in consistency_issues or "无需修复" in consistency_issues:
        return chapter_text

    # 检查是否通过（总分>=8）
    if "结论：[通过]" in consistency_issues or "结论：通过" in consistency_issues:
        return chapter_text

    prompt = SMART_FIX_PROMPT.format(
        consistency_issues=consistency_issues,
        novel_setting=novel_setting,
        character_state=character_state,
        global_summary=global_summary,
        plot_arcs=plot_arcs,
        chapter_text=chapter_text
    )

    llm_adapter = create_llm_adapter(
        interface_format=interface_format,
        base_url=base_url,
        model_name=model_name,
        api_key=api_key,
        temperature=temperature,
        max_tokens=max_tokens,
        timeout=timeout
    )

    print("\n[SmartFix] 根据评审结果进行修改...")

    response = llm_adapter.invoke(prompt)
    if not response:
        return "智能修改失败：无回复"

    print(f"[SmartFix] 修改完成，新内容长度：{len(response)}")

    return response.strip()
