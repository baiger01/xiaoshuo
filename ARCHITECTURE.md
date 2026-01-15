# AI小说生成器 - 技术架构文档

## 一、项目概述

这是一个基于大语言模型的长篇小说生成工具，核心目标是生成逻辑连贯、设定统一的网文小说。

## 二、核心生成流程

### 2.1 三阶段生成流水线

`
用户输入(主题/类型/章节数) 
    ↓
[阶段1] 架构生成 (architecture.py)
    ├── 核心种子 (core_seed)
    ├── 角色动力学 (character_dynamics) 
    ├── 世界观 (world_building)
    └── 三幕式情节 (plot_architecture)
    → 输出: Novel_architecture.txt
    ↓
[阶段2] 目录生成 (blueprint.py)
    ├── 读取架构文件
    ├── 分块生成章节目录(每块约30章)
    └── 每章包含: 标题/定位/目的/悬念/伏笔/简述
    → 输出: Novel_directory.txt
    ↓
[阶段3] 章节生成 (chapter.py)
    ├── 解析当前章节信息
    ├── 获取前3章摘要
    ├── 知识库向量检索
    ├── 构建章节提示词
    └── 生成章节正文
    → 输出: chapters/chapter_N.txt
`

### 2.2 关键数据流

`
story_template (故事走线模板)
    ↓ 合并到 combined_guidance
    ↓
architecture.py → 影响核心种子/角色/世界观/情节架构
    ↓
blueprint.py → 影响章节目录生成
    ↓
chapter.py → 通过目录信息间接影响章节生成
`

## 三、核心模块说明

### 3.1 架构生成 (novel_generator/architecture.py)

**输入参数:**
- topic: 小说主题
- genre: 类型
- number_of_chapters: 章节数
- word_number: 每章字数
- user_guidance: 用户指导
- story_template: 故事走线模板 (新增)

**生成步骤:**
1. core_seed_prompt → 核心种子(主题/冲突/主角设定)
2. character_dynamics_prompt → 角色动力学(人物关系/成长弧)
3. world_building_prompt → 世界观(背景/规则/势力)
4. plot_architecture_prompt → 三幕式情节架构

**模板联动方式:**
`python
combined_guidance = user_guidance
if story_template:
    combined_guidance = f"{user_guidance}\n\n【故事走线模板】\n{story_template}"
`
模板文本被拼接到每个生成步骤的提示词中。

### 3.2 目录生成 (novel_generator/blueprint.py)

**核心逻辑:**
- 读取 Novel_architecture.txt
- 根据 max_tokens 计算分块大小 (chunk_size)
- 分块生成章节目录，每块约30章
- 支持断点续传(检测已有目录继续生成)

**章节目录格式:**
`
第1章 - 标题
- 章节定位: 开篇引入
- 核心作用: 建立世界观
- 悬念密度: ★★★☆☆
- 伏笔设计: 神秘符文
- 转折程度: ★☆☆☆☆
- 章节简述: xxx
`

### 3.3 章节生成 (novel_generator/chapter.py)

**build_chapter_prompt() 构建提示词:**
1. 读取架构文件、目录文件、全局摘要、角色状态
2. 解析当前章节信息 (get_chapter_info_from_blueprint)
3. 获取前3章文本，生成摘要
4. 知识库检索相关内容
5. 组装最终提示词

**章节信息解析 (chapter_directory_parser.py):**
`python
chapter_info = {
    "chapter_number": 1,
    "chapter_title": "觉醒",
    "chapter_role": "开篇引入",
    "chapter_purpose": "建立世界观",
    "suspense_level": "★★★☆☆",
    "foreshadowing": "神秘符文",
    "plot_twist_level": "★☆☆☆☆",
    "chapter_summary": "xxx"
}
`

### 3.4 一致性检查 (consistency_checker.py)

检查章节内容与设定的一致性:
- 角色行为是否符合人设
- 剧情是否有逻辑冲突
- 世界观规则是否被违反

## 四、故事走线模板系统 (新增)

### 4.1 模板管理 (story_templates.py)

`python
# 模板存储在 story_templates.json
{
    "系统流": {
        "签到系统": "模板内容...",
        "任务系统": "模板内容..."
    },
    "重生类": {...},
    "末世类": {...}
}
`

### 4.2 模板选择UI (ui/story_template_window.py)

- 弹窗选择模板
- 支持添加/编辑/删除模板
- 选中后存入 story_template_var

### 4.3 当前联动方式

模板作为文本拼接到 combined_guidance，在以下环节生效:
1. 架构生成的4个步骤
2. 目录生成(一次性/分块)

**局限性:**
- 模板只是文本参考，模型"参考着用"
- 没有结构化的阶段控制
- 章节生成时不直接使用模板

## 五、知识库系统

### 5.1 向量存储 (novel_generator/vectorstore_utils.py)

- 使用 ChromaDB 存储向量
- 支持多种 Embedding 适配器

### 5.2 Embedding适配器 (embedding_adapters.py)

支持的接口:
- OpenAI
- Azure OpenAI  
- Ollama
- Gemini
- SiliconFlow
- 本地模型 (sentence-transformers)

## 六、提示词定义 (prompt_definitions.py)

核心提示词模板:
- core_seed_prompt: 核心种子生成
- character_dynamics_prompt: 角色动力学
- world_building_prompt: 世界观构建
- plot_architecture_prompt: 情节架构
- chapter_blueprint_prompt: 章节目录
- first_chapter_draft_prompt: 第一章生成
- next_chapter_draft_prompt: 后续章节生成

## 七、UI架构 (ui/)

- main_window.py: 主窗口，管理所有变量和状态
- novel_params_tab.py: 小说参数设置
- config_tab_simple.py: API配置
- generation_handlers.py: 生成按钮的处理逻辑
- story_template_window.py: 模板选择弹窗

## 八、文件输出结构

`
novels/小说名称/
├── Novel_architecture.txt    # 小说架构
├── Novel_directory.txt       # 章节目录
├── global_summary.txt        # 全局摘要
├── character_state.txt       # 角色状态
├── chapters/
│   ├── chapter_1.txt
│   ├── chapter_2.txt
│   └── ...
└── vectorstore/              # 向量数据库
`

## 九、模板与项目联动的改进方向

### 当前状态
模板 → 文本拼接 → combined_guidance → 架构/目录生成

### 可改进方向
1. **目录生成时结构化传入模板阶段规划**
   - 让目录的章节分布更贴合模板节奏
   
2. **章节生成时感知当前阶段**
   - 根据章节号判断所处阶段
   - 注入该阶段的爽点/冲突要求

3. **一致性检查联动**
   - 检查章节是否符合模板规划的节奏
