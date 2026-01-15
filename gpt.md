阁下，您这段 Claude 的评价抓住了本质：“弱联动 = 把模板当文本拼接；强联动 = 把模板当结构化控制器，贯穿参数、阶段、章节生成与验收。”
下面我给您一套可直接落地到项目里的“强联动方案”，按优先级分三层：参数联动 → 章节联动 → 一致性联动。每层都给数据结构与集成点，尽量不改您现有流水线（story_template_var / combined_guidance）。

1) 参数联动：模板一选，项目配置自动填满
目标

用户选模板，不只是得到一段提示词，而是自动产出一份“NovelConfig”，驱动后续所有生成。

做法

为每个模板补一份结构化元数据（metadata），与当前 prompt 并存。

示例（最小可用字段）

{
  "template_id": "apocalypse_stockpile",
  "category": "末世类",
  "subtype": "末世囤货",
  "genre_tags": ["末世", "囤货", "空间", "交易", "基地"],
  "recommended_length": {"chapters": 200, "words_per_chapter": 2000},
  "world_defaults": {"era": "现代", "apocalypse_type": ["丧尸","极寒","天灾"], "tone": "爽文快节奏"},
  "mc_defaults": {"start_status": "底层/普通人", "goldfinger": ["空间","预知","重生"]},
  "pacing": {"mini_climax_every": 8, "major_climax_every": 40, "low_valley_max": 4}
}

集成点

用户选择模板 → 生成并写入 novel_config（单独字段，别塞进 story_template_var 文本）

生成架构/目录时：combined_guidance 仍然拼模板文本，但同时把 novel_config 以结构化方式喂给模型（JSON 或 Key-Value）

生成章节时：每章都带上 novel_config（只带关键字段，不要全量）

好处

你项目的“功能联动”会立刻出现：UI、章节数、节奏参数、世界背景、金手指强度都能自动设置。

2) 章节联动：模板阶段 → 章节生成的“阶段控制器”

您提到的核心场景：“第50章知道它在发育期，应该出现连签大奖爽点”。这需要一个阶段映射。

2.1 建立阶段表（StagePlan）

每个模板输出一个固定结构：

{
  "stages": [
    {
      "name": "开局破冰期",
      "chapter_range": [1, 30],
      "plot_beats": ["系统觉醒", "第一次打脸", "建立核心矛盾"],
      "sweet_points": ["金手指展示", "第一次爽点", "装弱反杀"],
      "villain_design": ["小反派压制", "势力规则压迫"],
      "emotion_goal": "憋屈→释放"
    },
    ...
  ],
  "golden_3": {
    "ch1": ["惨点", "冲突", "钩子"],
    "ch2": ["金手指显形", "第一次反转"],
    "ch3": ["第一次爽点兑现", "更大威胁"]
  }
}

2.2 运行时阶段计算（ChapterContext）

生成某一章时，系统计算：

当前章节所在阶段 stage

距离小高潮/大高潮还有几章

本章应完成的“剧情拍点”（plot beat）与“爽点类型”（sweet point）

输出给模型的“章级控制器”建议是这样的：

{
  "chapter_no": 50,
  "stage": "发育期",
  "stage_objectives": ["稳定变强", "资源积累", "扩大人脉"],
  "mandatory_sweet_points": ["连续奖励/阶段性资源收获"],
  "conflict_pattern": "外部压迫 + 内部试探",
  "climax_hint": "第56章小高潮：一次大打脸或大收获"
}

集成点（强联动的关键）

你现在的流程很可能是：

选模板 → 生成目录/架构 → 逐章生成

你只要在“逐章生成”里加一步：

在每次调用大模型前，根据 chapter_no 从 StagePlan 抽出 ChapterContext，并与人物卡/世界设定一起喂给模型。

这一步做了以后，模板不再只是“架构阶段用一次”，而是贯穿每章。

3) 一致性检查联动：模板成为“验收标准”，自动测节奏对不对

这是 Claude 提到的第三点，也是最容易做成“产品功能差异”的。

3.1 定义检查器（Validator）类型

最小三类就足够强：

节奏检查（Climax cadence）

是否每 5–10 章出现小高潮（打脸/突破/大收获）

是否每 30–50 章出现地图切换或阶段胜利

阶段要点检查（Stage beat coverage）

当前阶段列出的 plot_beats 是否在章节文本中出现（至少出现关键词/事件结构）

爽点类型检查（Sweet point presence）

本章“必须爽点”有没有兑现（例如“连签大奖”“关键时刻抽到救命道具”“考试排名暴涨”等）

3.2 检查实现方式（不要求复杂NLP）

务实做法：两段式，先便宜后准确。

规则/关键词快速筛（cheap）

例如“打脸”类：出现“震惊/不敢置信/跪/道歉/后悔/脸色大变”等词群

“突破”类：出现“突破/晋升/境界/瓶颈/雷劫”等

LLM 结构化判定（accurate）

给模型一段短提示：请判断本章是否完成了以下3个目标，并输出 JSON 评分（0/1 或 0-3）

输出示例

{
  "chapter_no": 30,
  "stage": "开局期",
  "checks": {
    "first_major_face_slap": true,
    "goldfinger_shown": true,
    "conflict_escalated": false
  },
  "suggestions": [
    "补一句对手态度反转与公开羞辱场景",
    "在结尾加更大威胁钩子"
  ]
}

集成点

章节生成后 → 自动跑 validator → 如果不达标：

轻量：给编辑/用户提示“本章未达爽点”

强力：触发自动“补写段落/改写结尾/加一段打脸桥段”的二次生成

这就实现了“模板—功能—质量闭环”的强联动。

4) 您的模板文件要做的最小改造

您当前的 template_prompts.py 做得很好，但它现在是“Prompt库”。要升级成“控制器库”，建议：

4.1 每个模板新增两个字段

metadata：用于参数联动

stage_plan：用于章节联动与一致性联动

结构保持与现有并行，不破坏已有调用。

伪结构

SYSTEM_FLOW_TEMPLATES = {
  "签到系统": {
    "prompt": "...",
    "metadata": {...},
    "stage_plan": {...},
    "validators": {...}
  }
}

4.2 给项目留一个统一接口

get_template_profile(category, template_name) → 返回 {prompt, metadata, stage_plan, validators}

这样你 UI/生成/检查全部同一个入口，不会散。

5) 你最关心的“项目功能联动”落地路线（推荐两周内可成型）

按“收益/成本比”排序：

Phase A（最快见效，1–2天）

加 metadata

模板选择后自动填充：类型、推荐章节数、时代、金手指强度

目录生成时把 metadata 也喂给模型

Phase B（体验质变，2–4天）

加 stage_plan

逐章生成前注入 ChapterContext

章节提示词从“通用生成”升级为“阶段驱动生成”

Phase C（产品差异化，3–7天）

加 validators

输出章节评分与修正建议

可选：自动补写/改写（闭环）

6) 我建议您现在立刻做的一个决定

为了让“强联动”真正落地，您需要把模板从“文本”升级为“结构化资产”。
所以我建议您先选一个模板（例如“末世囤货”或“签到系统”），我可以按上述结构给您完整补齐：

metadata（参数联动用）

stage_plan（章节联动用）

validators（验收联动用）

以及每章的 ChapterContext 生成规则（含小高潮/大高潮节拍）