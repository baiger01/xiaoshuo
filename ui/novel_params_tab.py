# ui/novel_params_tab.py
# -*- coding: utf-8 -*-
import customtkinter as ctk
from tkinter import filedialog, messagebox
from ui.context_menu import TextWidgetContextMenu
from tooltips import tooltips

def build_novel_params_area(self, start_row=1):
    self.params_frame = ctk.CTkScrollableFrame(self.right_frame, orientation="vertical")
    self.params_frame.grid(row=start_row, column=0, sticky="nsew", padx=5, pady=5)
    self.params_frame.columnconfigure(1, weight=1)

    # 1) 主题(Topic)
    create_label_with_help_for_novel_params(self, parent=self.params_frame, label_text="主题(Topic):", tooltip_key="topic", row=0, column=0, font=("Microsoft YaHei", 12), sticky="ne")
    
    # 主题输入框和AI生成按钮的容器
    topic_frame = ctk.CTkFrame(self.params_frame)
    topic_frame.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")
    topic_frame.columnconfigure(0, weight=1)
    topic_frame.rowconfigure(0, weight=1)
    
    self.topic_text = ctk.CTkTextbox(topic_frame, height=80, wrap="word", font=("Microsoft YaHei", 12))
    TextWidgetContextMenu(self.topic_text)
    self.topic_text.grid(row=0, column=0, padx=(0,5), pady=5, sticky="nsew")
    if hasattr(self, 'topic_default') and self.topic_default:
        self.topic_text.insert("0.0", self.topic_default)
    
    # AI按钮容器
    ai_buttons_frame = ctk.CTkFrame(topic_frame)
    ai_buttons_frame.grid(row=0, column=1, padx=(0,5), pady=5, sticky="ne")
    
    # AI自动生成主题按钮
    ai_topic_btn = ctk.CTkButton(
        ai_buttons_frame, 
        text="AI生成", 
        width=80,
        command=self.generate_ai_topic,
        font=("Microsoft YaHei", 12),
        fg_color="#2E8B57"
    )
    ai_topic_btn.grid(row=0, column=0, padx=2, pady=2, sticky="ew")
    
    # AI润色按钮
    ai_polish_btn = ctk.CTkButton(
        ai_buttons_frame, 
        text="AI润色", 
        width=80,
        command=self.polish_ai_topic,
        font=("Microsoft YaHei", 12),
        fg_color="#9932CC"
    )
    ai_polish_btn.grid(row=1, column=0, padx=2, pady=2, sticky="ew")

    # 2) 类型(Genre) - 改为下拉框
    create_label_with_help_for_novel_params(self, parent=self.params_frame, label_text="类型(Genre):", tooltip_key="genre", row=1, column=0, font=("Microsoft YaHei", 12))
    
    # 热门小说类型列表（精简版，常用类型）及其说明
    genre_definitions = {
        "玄幻": "以东方元素为主，包含修炼、异能、神魔等超自然设定",
        "都市": "现代城市背景，讲述都市生活、职场、商战等故事",
        "仙侠": "以修仙求道为主题，追求长生不老、飞升成仙",
        "科幻": "基于科学技术的幻想，包含未来科技、外星文明等",
        "历史": "以真实历史为背景，可能包含架空或穿越元素",
        "军事": "以战争、军队为主题，展现军人风采和战争场面",
        "悬疑": "以推理、解谜为核心，充满悬念和反转",
        "言情": "以爱情为主线，注重情感描写和人物关系",
        "武侠": "江湖恩怨、侠义精神，传统武术和门派争斗",
        "奇幻": "西方魔法世界观，包含精灵、魔法、龙等元素",
        "游戏": "游戏世界为背景，或现实与游戏交织的故事",
        "灵异": "鬼怪、灵魂、超自然现象为主题的恐怖悬疑",
        "末世": "世界末日或灾难后的生存故事，丧尸、废土等",
        "穿越重生": "主角穿越时空或重生，利用先知改变命运",
        "系统流": "主角获得系统辅助，通过任务升级变强",
        "无限流": "穿梭于不同世界或副本，完成任务求生",
        "古代言情": "古代背景的爱情故事，宫廷、江湖等",
        "现代言情": "现代都市背景的爱情故事",
        "豪门总裁": "商业精英与普通人的爱情故事",
        "青春校园": "校园生活、青春成长、初恋等主题",
        "修真": "道家修炼体系，追求天道、渡劫飞升",
        "异能": "主角拥有超能力，在现代或异世界冒险",
        "机甲": "巨型机器人战斗，科幻战争题材",
        "星际": "宇宙探索、星际战争、外星文明",
        "刑侦推理": "刑事案件侦破，注重逻辑推理",
        "快穿": "快速穿越多个小世界完成任务",
        "种田文": "经营发展类，从零开始建设家园或势力",
        "其他": "不在以上分类中的其他类型，可自行输入"
    }
    
    genre_options = list(genre_definitions.keys())
    
    # 创建类型选择框架
    genre_frame = ctk.CTkFrame(self.params_frame)
    genre_frame.grid(row=1, column=1, padx=5, pady=5, sticky="ew")
    genre_frame.columnconfigure(0, weight=1)
    
    genre_combobox = ctk.CTkComboBox(
        genre_frame, 
        values=genre_options,
        variable=self.genre_var, 
        font=("Microsoft YaHei", 12),
        width=150,
        dropdown_hover_color="#3B8ED0",
        state="normal"  # 允许手动输入自定义类型
    )
    genre_combobox.grid(row=0, column=0, padx=(0,5), sticky="ew")
    
    # 故事走线按钮
    story_template_btn = ctk.CTkButton(
        genre_frame,
        text="故事走线",
        width=80,
        command=self.show_story_template_window,
        font=("Microsoft YaHei", 12),
        fg_color="#FF8C00"
    )
    story_template_btn.grid(row=0, column=1, padx=5, sticky="w")
    
    # 类型说明标签
    genre_desc_label = ctk.CTkLabel(
        genre_frame, 
        text="", 
        font=("Microsoft YaHei", 10),
        text_color="gray",
        wraplength=250,
        anchor="w"
    )
    genre_desc_label.grid(row=0, column=2, padx=5, sticky="w")
    
    # 更新类型说明的函数
    def update_genre_description(*args):
        current_genre = self.genre_var.get()
        desc = genre_definitions.get(current_genre, "自定义类型")
        genre_desc_label.configure(text=desc)
    
    # 绑定变量变化事件
    self.genre_var.trace_add("write", update_genre_description)
    # 初始化显示
    update_genre_description()

    # 3) 章节数 & 每章字数
    row_for_chapter_and_word = 2
    create_label_with_help_for_novel_params(self, parent=self.params_frame, label_text="章节数 & 每章字数:", tooltip_key="num_chapters", row=row_for_chapter_and_word, column=0, font=("Microsoft YaHei", 12))
    chapter_word_frame = ctk.CTkFrame(self.params_frame)
    chapter_word_frame.grid(row=row_for_chapter_and_word, column=1, padx=5, pady=5, sticky="ew")
    chapter_word_frame.columnconfigure((0, 1, 2, 3), weight=0)
    num_chapters_label = ctk.CTkLabel(chapter_word_frame, text="章节数:", font=("Microsoft YaHei", 12))
    num_chapters_label.grid(row=0, column=0, padx=5, pady=5, sticky="e")
    num_chapters_entry = ctk.CTkEntry(chapter_word_frame, textvariable=self.num_chapters_var, width=60, font=("Microsoft YaHei", 12))
    num_chapters_entry.grid(row=0, column=1, padx=5, pady=5, sticky="w")
    word_number_label = ctk.CTkLabel(chapter_word_frame, text="每章字数:", font=("Microsoft YaHei", 12))
    word_number_label.grid(row=0, column=2, padx=(15, 5), pady=5, sticky="e")
    word_number_entry = ctk.CTkEntry(chapter_word_frame, textvariable=self.word_number_var, width=60, font=("Microsoft YaHei", 12))
    word_number_entry.grid(row=0, column=3, padx=5, pady=5, sticky="w")

    # 4) 保存路径
    row_fp = 3
    create_label_with_help_for_novel_params(self, parent=self.params_frame, label_text="保存路径:", tooltip_key="filepath", row=row_fp, column=0, font=("Microsoft YaHei", 12))
    self.filepath_frame = ctk.CTkFrame(self.params_frame)
    self.filepath_frame.grid(row=row_fp, column=1, padx=5, pady=5, sticky="nsew")
    self.filepath_frame.columnconfigure(0, weight=1)
    filepath_entry = ctk.CTkEntry(self.filepath_frame, textvariable=self.filepath_var, font=("Microsoft YaHei", 12))
    filepath_entry.grid(row=0, column=0, padx=5, pady=5, sticky="ew")
    browse_btn = ctk.CTkButton(self.filepath_frame, text="浏览...", command=self.browse_folder, width=60, font=("Microsoft YaHei", 12))
    browse_btn.grid(row=0, column=1, padx=5, pady=5, sticky="e")

    # 5) 章节号 - 自动获取当前状态
    row_chap_num = 4
    create_label_with_help_for_novel_params(self, parent=self.params_frame, label_text="当前章节:", tooltip_key="chapter_num", row=row_chap_num, column=0, font=("Microsoft YaHei", 12))
    
    # 章节号显示和刷新按钮的容器
    chapter_frame = ctk.CTkFrame(self.params_frame)
    chapter_frame.grid(row=row_chap_num, column=1, padx=5, pady=5, sticky="ew")
    chapter_frame.columnconfigure(0, weight=1)
    
    chapter_num_entry = ctk.CTkEntry(chapter_frame, textvariable=self.chapter_num_var, width=80, font=("Microsoft YaHei", 12))
    chapter_num_entry.grid(row=0, column=0, padx=5, pady=5, sticky="w")
    
    # 自动获取章节号按钮
    auto_chapter_btn = ctk.CTkButton(
        chapter_frame, 
        text="自动获取", 
        width=80,
        command=self.auto_get_chapter_num,
        font=("Microsoft YaHei", 12),
        fg_color="#1E90FF"
    )
    auto_chapter_btn.grid(row=0, column=1, padx=5, pady=5, sticky="w")

    # 6) 内容指导
    row_user_guide = 5
    create_label_with_help_for_novel_params(self, parent=self.params_frame, label_text="内容指导:", tooltip_key="user_guidance", row=row_user_guide, column=0, font=("Microsoft YaHei", 12), sticky="ne")
    self.user_guide_text = ctk.CTkTextbox(self.params_frame, height=80, wrap="word", font=("Microsoft YaHei", 12))
    TextWidgetContextMenu(self.user_guide_text)
    self.user_guide_text.grid(row=row_user_guide, column=1, padx=5, pady=5, sticky="nsew")
    if hasattr(self, 'user_guidance_default') and self.user_guidance_default:
        self.user_guide_text.insert("0.0", self.user_guidance_default)

    # 7) 可选元素：核心人物/关键道具/空间坐标/时间压力
    row_idx = 6
    create_label_with_help_for_novel_params(self, parent=self.params_frame, label_text="核心人物:", tooltip_key="characters_involved", row=row_idx, column=0, font=("Microsoft YaHei", 12))
    
    # 核心人物输入框+按钮容器
    char_inv_frame = ctk.CTkFrame(self.params_frame)
    char_inv_frame.grid(row=row_idx, column=1, padx=5, pady=5, sticky="nsew")
    char_inv_frame.columnconfigure(0, weight=1)
    char_inv_frame.rowconfigure(0, weight=1)
    
    # 三行文本输入框
    self.char_inv_text = ctk.CTkTextbox(char_inv_frame, height=60, wrap="word", font=("Microsoft YaHei", 12))
    self.char_inv_text.grid(row=0, column=0, padx=(0,5), pady=5, sticky="nsew")
    if hasattr(self, 'characters_involved_var'):
        self.char_inv_text.insert("0.0", self.characters_involved_var.get())
    
    # 导入按钮
    import_btn = ctk.CTkButton(char_inv_frame, text="导入", width=60, 
                             command=self.show_character_import_window,
                             font=("Microsoft YaHei", 12))
    import_btn.grid(row=0, column=1, padx=(0,5), pady=5, sticky="e")
    row_idx += 1
    create_label_with_help_for_novel_params(self, parent=self.params_frame, label_text="关键道具:", tooltip_key="key_items", row=row_idx, column=0, font=("Microsoft YaHei", 12))
    key_items_entry = ctk.CTkEntry(self.params_frame, textvariable=self.key_items_var, font=("Microsoft YaHei", 12))
    key_items_entry.grid(row=row_idx, column=1, padx=5, pady=5, sticky="ew")
    row_idx += 1
    create_label_with_help_for_novel_params(self, parent=self.params_frame, label_text="空间坐标:", tooltip_key="scene_location", row=row_idx, column=0, font=("Microsoft YaHei", 12))
    scene_loc_entry = ctk.CTkEntry(self.params_frame, textvariable=self.scene_location_var, font=("Microsoft YaHei", 12))
    scene_loc_entry.grid(row=row_idx, column=1, padx=5, pady=5, sticky="ew")
    row_idx += 1
    create_label_with_help_for_novel_params(self, parent=self.params_frame, label_text="时间压力:", tooltip_key="time_constraint", row=row_idx, column=0, font=("Microsoft YaHei", 12))
    time_const_entry = ctk.CTkEntry(self.params_frame, textvariable=self.time_constraint_var, font=("Microsoft YaHei", 12))
    time_const_entry.grid(row=row_idx, column=1, padx=5, pady=5, sticky="ew")

def build_optional_buttons_area(self, start_row=2):
    self.optional_btn_frame = ctk.CTkFrame(self.right_frame)
    self.optional_btn_frame.grid(row=start_row, column=0, sticky="ew", padx=5, pady=5)
    self.optional_btn_frame.columnconfigure((0, 1, 2, 3, 4), weight=1)

    self.btn_check_consistency = ctk.CTkButton(
        self.optional_btn_frame, text="一致性检查", command=self.do_consistency_check, 
        font=("Microsoft YaHei", 12), width=100  # 固定宽度
    )
    self.btn_check_consistency.grid(row=0, column=0, padx=5, pady=5, sticky="ew")

    # 新增智能修改按钮
    self.btn_smart_fix = ctk.CTkButton(
        self.optional_btn_frame, text="智能修改", command=self.do_smart_fix,
        font=("Microsoft YaHei", 12), width=100, fg_color="#FF6B35"
    )
    self.btn_smart_fix.grid(row=1, column=0, padx=5, pady=5, sticky="ew")

    self.btn_import_knowledge = ctk.CTkButton(
        self.optional_btn_frame, text="导入知识库", command=self.import_knowledge_handler,
        font=("Microsoft YaHei", 12), width=100
    )
    self.btn_import_knowledge.grid(row=0, column=1, padx=5, pady=5, sticky="ew")

    self.btn_clear_vectorstore = ctk.CTkButton(
        self.optional_btn_frame, text="清空向量库", fg_color="red", 
        command=self.clear_vectorstore_handler, font=("Microsoft YaHei", 12), width=100
    )
    self.btn_clear_vectorstore.grid(row=0, column=2, padx=5, pady=5, sticky="ew")

    self.plot_arcs_btn = ctk.CTkButton(
        self.optional_btn_frame, text="查看剧情要点", command=self.show_plot_arcs_ui,
        font=("Microsoft YaHei", 12), width=100
    )
    self.plot_arcs_btn.grid(row=0, column=3, padx=5, pady=5, sticky="ew")

    # 新增角色库按钮
    self.role_library_btn = ctk.CTkButton(
        self.optional_btn_frame, text="角色库", command=self.show_role_library,
        font=("Microsoft YaHei", 12), width=100
    )
    self.role_library_btn.grid(row=0, column=4, padx=5, pady=5, sticky="ew")

def create_label_with_help_for_novel_params(self, parent, label_text, tooltip_key, row, column, font=None, sticky="e", padx=5, pady=5):
    frame = ctk.CTkFrame(parent)
    frame.grid(row=row, column=column, padx=padx, pady=pady, sticky=sticky)
    frame.columnconfigure(0, weight=0)
    label = ctk.CTkLabel(frame, text=label_text, font=font)
    label.pack(side="left")
    btn = ctk.CTkButton(frame, text="?", width=22, height=22, font=("Microsoft YaHei", 10),
                        command=lambda: messagebox.showinfo("参数说明", tooltips.get(tooltip_key, "暂无说明")))
    btn.pack(side="left", padx=3)
    return frame
