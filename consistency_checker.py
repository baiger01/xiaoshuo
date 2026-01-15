# consistency_checker.py
# -*- coding: utf-8 -*-
from llm_adapters import create_llm_adapter

# ============== 增加对“剧情要点/未解决冲突”进行检查的可选引导 ==============
CONSISTENCY_PROMPT = """\
请检查下面的小说设定与最新章节是否存在明显冲突或不一致之处，如有请列出：
- 小说设定：
{novel_setting}

- 角色状态（可能包含重要信息）：
{character_state}

- 前文摘要：
{global_summary}

- 已记录的未解决冲突或剧情要点：
{plot_arcs}  # 若为空可能不输出

- 最新章节内容：
{chapter_text}

如果存在冲突或不一致，请说明；如果在未解决冲突中有被忽略或需要推进的地方，也请提及；否则请返回“无明显冲突”。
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
    timeout: int = 600
) -> str:
    """
    调用模型做简单的一致性检查。可扩展更多提示或校验规则。
    新增: 会额外检查对“未解决冲突或剧情要点”（plot_arcs）的衔接情况。
    """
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

    # 调试日志
    print("\n[ConsistencyChecker] Prompt >>>", prompt)

    response = llm_adapter.invoke(prompt)
    if not response:
        return "审校Agent无回复"
    
    # 调试日志
    print("[ConsistencyChecker] Response <<<", response)

    return response

# ============== 智能修改功能 ==============
SMART_FIX_PROMPT = """\
请根据一致性审查发现的问题，对当前章节进行针对性修改。

【一致性审查结果】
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
1. 针对审查结果中指出的每个问题进行修正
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
    consistency_issues: str = None  # 新增：一致性检查结果
) -> str:
    """
    智能修改章节内容，根据一致性检查结果进行针对性修正
    """
    # 如果没有提供一致性检查结果，先进行检查
    if not consistency_issues:
        print("[SmartFix] 未提供一致性检查结果，先进行检查...")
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
            timeout=timeout
        )
        print(f"[SmartFix] 一致性检查结果：{consistency_issues[:200]}...")
    
    # 如果没有发现问题，直接返回原文
    if "无明显冲突" in consistency_issues or not consistency_issues.strip():
        return chapter_text + "\n\n【智能修改说明】未发现需要修改的问题，保持原文不变。"
    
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

    print("\n[SmartFix] 根据一致性检查结果进行修改...")
    print(f"[SmartFix] 发现的问题：{consistency_issues[:300]}...")

    response = llm_adapter.invoke(prompt)
    if not response:
        return "智能修改失败：无回复"
    
    print(f"[SmartFix] 修改完成，新内容长度：{len(response)}")

    return response.strip()