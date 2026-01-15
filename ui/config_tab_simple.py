# ui/config_tab_simple.py
# -*- coding: utf-8 -*-
from tkinter import messagebox
import customtkinter as ctk
from config_manager import load_config, save_config
from tooltips import tooltips

def create_label_with_help(self, parent, label_text, tooltip_key, row, column,
                           font=None, sticky="e", padx=5, pady=5):
    """
    封装一个带"?"按钮的Label，用于展示提示信息。
    """
    frame = ctk.CTkFrame(parent)
    frame.grid(row=row, column=column, padx=padx, pady=pady, sticky=sticky)
    frame.columnconfigure(0, weight=0)

    label = ctk.CTkLabel(frame, text=label_text, font=font)
    label.pack(side="left")

    btn = ctk.CTkButton(
        frame,
        text="?",
        width=22,
        height=22,
        font=("Microsoft YaHei", 10),
        command=lambda: messagebox.showinfo("参数说明", tooltips.get(tooltip_key, "暂无说明"))
    )
    btn.pack(side="left", padx=3)

    return frame

def build_config_tabview(self):
    """
    创建包含 LLM Model settings 和 Embedding settings 的选项卡。
    """
    self.config_tabview = ctk.CTkTabview(self.config_frame)
    self.config_tabview.grid(row=0, column=0, sticky="we", padx=5, pady=5)

    self.ai_config_tab = self.config_tabview.add("大模型设置")
    self.embeddings_config_tab = self.config_tabview.add("向量模型设置")
    self.file_config_tab = self.config_tabview.add("文件路径设置")

    build_ai_config_tab_simple(self)
    build_embeddings_config_tab_simple(self)
    build_file_config_tab(self)

def build_ai_config_tab_simple(self):
    """简化的LLM配置界面"""
    # 初始化UI布局
    for i in range(8):
        self.ai_config_tab.grid_rowconfigure(i, weight=0)
    self.ai_config_tab.grid_columnconfigure(0, weight=0)
    self.ai_config_tab.grid_columnconfigure(1, weight=1)
    self.ai_config_tab.grid_columnconfigure(2, weight=0)

    row_start = 0
    
    # 1) API Key
    create_label_with_help(self, self.ai_config_tab, "API密钥:", "api_key", row_start, 0)
    api_key_entry = ctk.CTkEntry(
        self.ai_config_tab, 
        textvariable=self.api_key_var,
        font=("Microsoft YaHei", 12),
        show="*"
    )
    api_key_entry.grid(row=row_start, column=1, columnspan=2, padx=5, pady=5, sticky="nsew")
    
    # 2) Base URL
    create_label_with_help(self, self.ai_config_tab, "接口地址:", "base_url", row_start+1, 0)
    base_url_entry = ctk.CTkEntry(
        self.ai_config_tab, 
        textvariable=self.base_url_var,
        font=("Microsoft YaHei", 12)
    )
    base_url_entry.grid(row=row_start+1, column=1, columnspan=2, padx=5, pady=5, sticky="nsew")
    
    # 3) 接口格式
    create_label_with_help(self, self.ai_config_tab, "接口格式:", "interface_format", row_start+2, 0)
    interface_options = ["OpenAI", "Azure OpenAI", "Ollama", "DeepSeek", "Gemini", "ML Studio"]
    interface_dropdown = ctk.CTkOptionMenu(
        self.ai_config_tab,
        values=interface_options,
        variable=self.interface_format_var,
        font=("Microsoft YaHei", 12)
    )
    interface_dropdown.grid(row=row_start+2, column=1, columnspan=2, padx=5, pady=5, sticky="nsew")
    
    # 4) 当前配置（模型选择）
    create_label_with_help(self, self.ai_config_tab, "当前模型:", "model_name", row_start+3, 0)
    # 将 combobox 保存为实例变量，以便在 main_window.py 中访问
    self.model_name_combobox = ctk.CTkComboBox(
        self.ai_config_tab, 
        variable=self.model_name_var,
        font=("Microsoft YaHei", 12),
        values=["请先获取可用模型"],  # 提示用户先获取模型
        state="normal"  # 允许手动输入
    )
    self.model_name_combobox.grid(row=row_start+3, column=1, columnspan=2, padx=5, pady=5, sticky="nsew")
    
    # 5) Temperature
    create_label_with_help(self, self.ai_config_tab, "创造性:", "temperature", row_start+4, 0)
    def update_temp_label(value):
        self.temp_value_label.configure(text=f"{float(value):.2f}")
    temp_scale = ctk.CTkSlider(
        self.ai_config_tab, 
        from_=0.0, 
        to=2.0, 
        number_of_steps=200, 
        command=update_temp_label,
        variable=self.temperature_var
    )
    temp_scale.grid(row=row_start+4, column=1, padx=5, pady=5, sticky="we")
    self.temp_value_label = ctk.CTkLabel(
        self.ai_config_tab, 
        text=f"{self.temperature_var.get():.2f}",
        font=("Microsoft YaHei", 12)
    )
    self.temp_value_label.grid(row=row_start+4, column=2, padx=5, pady=5, sticky="w")
    
    # 6) Max Tokens
    create_label_with_help(self, self.ai_config_tab, "最大字数:", "max_tokens", row_start+5, 0)
    def update_max_tokens_label(value):
        self.max_tokens_value_label.configure(text=str(int(float(value))))
    max_tokens_slider = ctk.CTkSlider(
        self.ai_config_tab, 
        from_=0, 
        to=102400, 
        number_of_steps=100, 
        command=update_max_tokens_label,
        variable=self.max_tokens_var
    )
    max_tokens_slider.grid(row=row_start+5, column=1, padx=5, pady=5, sticky="we")
    self.max_tokens_value_label = ctk.CTkLabel(
        self.ai_config_tab, 
        text=str(self.max_tokens_var.get()),
        font=("Microsoft YaHei", 12)
    )
    self.max_tokens_value_label.grid(row=row_start+5, column=2, padx=5, pady=5, sticky="w")
    
    # 7) Timeout
    create_label_with_help(self, self.ai_config_tab, "超时时间(秒):", "timeout", row_start+6, 0)
    def update_timeout_label(value):
        self.timeout_value_label.configure(text=str(int(float(value))))
    timeout_slider = ctk.CTkSlider(
        self.ai_config_tab, 
        from_=0, 
        to=3600, 
        number_of_steps=3600, 
        command=update_timeout_label,
        variable=self.timeout_var
    )
    timeout_slider.grid(row=row_start+6, column=1, padx=5, pady=5, sticky="we")
    self.timeout_value_label = ctk.CTkLabel(
        self.ai_config_tab, 
        text=str(self.timeout_var.get()),
        font=("Microsoft YaHei", 12)
    )
    self.timeout_value_label.grid(row=row_start+6, column=2, padx=5, pady=5, sticky="w")
    
    # 测试按钮和查看模型按钮
    btn_test_frame = ctk.CTkFrame(self.ai_config_tab)
    btn_test_frame.grid(row=row_start+7, column=0, columnspan=3, padx=5, pady=5, sticky="ew")
    btn_test_frame.columnconfigure(0, weight=1)
    btn_test_frame.columnconfigure(1, weight=1)
    
    test_btn = ctk.CTkButton(
        btn_test_frame, 
        text="测试配置", 
        command=self.test_llm_config,
        font=("Microsoft YaHei", 12)
    )
    test_btn.grid(row=0, column=0, padx=2, pady=2, sticky="ew")
    
    fetch_models_btn = ctk.CTkButton(
        btn_test_frame,
        text="查看可用模型",
        command=self.fetch_available_models,
        font=("Microsoft YaHei", 12),
        fg_color="#2E8B57"
    )
    fetch_models_btn.grid(row=0, column=1, padx=2, pady=2, sticky="ew")

def build_embeddings_config_tab_simple(self):
    """简化的Embedding配置界面"""
    def on_embedding_interface_changed(new_value):
        self.embedding_interface_format_var.set(new_value)
        # 根据接口类型设置默认URL和模型
        if new_value == "本地模型":
            self.embedding_url_var.set("（本地模型无需配置）")
            self.embedding_api_key_var.set("（本地模型无需配置）")
            self.embedding_model_name_var.set("text2vec-base-chinese")
            # 更新模型下拉列表为本地模型
            local_models = ["text2vec-base-chinese", "bge-small-zh", "bge-base-zh", "all-MiniLM-L6-v2"]
            self.embedding_model_name_combobox.configure(values=local_models)
        elif new_value == "Ollama":
            self.embedding_url_var.set("http://localhost:11434/api")
        elif new_value == "ML Studio":
            self.embedding_url_var.set("http://localhost:1234/v1")
        elif new_value == "OpenAI":
            self.embedding_url_var.set("https://api.openai.com/v1")
            self.embedding_model_name_var.set("text-embedding-ada-002")
        elif new_value == "Azure OpenAI":
            self.embedding_url_var.set("https://[az].openai.azure.com/openai/deployments/[model]/embeddings?api-version=2023-05-15")
        elif new_value == "DeepSeek":
            self.embedding_url_var.set("https://api.deepseek.com/v1")
        elif new_value == "Gemini":
            self.embedding_url_var.set("https://generativelanguage.googleapis.com/v1beta/")
            self.embedding_model_name_var.set("models/text-embedding-004")
        elif new_value == "SiliconFlow":
            self.embedding_url_var.set("https://api.siliconflow.cn/v1/embeddings")

    for i in range(6):
        self.embeddings_config_tab.grid_rowconfigure(i, weight=0)
    self.embeddings_config_tab.grid_columnconfigure(0, weight=0)
    self.embeddings_config_tab.grid_columnconfigure(1, weight=1)
    self.embeddings_config_tab.grid_columnconfigure(2, weight=0)

    # 1) Embedding 接口格式（放在最前面，方便切换）
    create_label_with_help(self, parent=self.embeddings_config_tab, label_text="接口格式:", tooltip_key="embedding_intexrface_format", row=0, column=0, font=("Microsoft YaHei", 12))
    emb_interface_options = ["本地模型", "DeepSeek", "OpenAI", "Azure OpenAI", "Gemini", "Ollama", "ML Studio", "SiliconFlow"]
    emb_interface_dropdown = ctk.CTkOptionMenu(self.embeddings_config_tab, values=emb_interface_options, variable=self.embedding_interface_format_var, command=on_embedding_interface_changed, font=("Microsoft YaHei", 12))
    emb_interface_dropdown.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")

    # 2) Embedding API Key
    create_label_with_help(self, parent=self.embeddings_config_tab, label_text="向量API密钥:", tooltip_key="embedding_api_key", row=1, column=0, font=("Microsoft YaHei", 12))
    emb_api_key_entry = ctk.CTkEntry(self.embeddings_config_tab, textvariable=self.embedding_api_key_var, font=("Microsoft YaHei", 12), show="*")
    emb_api_key_entry.grid(row=1, column=1, padx=5, pady=5, sticky="nsew")

    # 3) Embedding Base URL
    create_label_with_help(self, parent=self.embeddings_config_tab, label_text="接口地址:", tooltip_key="embedding_url", row=2, column=0, font=("Microsoft YaHei", 12))
    emb_url_entry = ctk.CTkEntry(self.embeddings_config_tab, textvariable=self.embedding_url_var, font=("Microsoft YaHei", 12))
    emb_url_entry.grid(row=2, column=1, padx=5, pady=5, sticky="nsew")

    # 4) Embedding Model Name (使用ComboBox)
    create_label_with_help(self, parent=self.embeddings_config_tab, label_text="当前模型:", tooltip_key="embedding_model_name", row=3, column=0, font=("Microsoft YaHei", 12))
    self.embedding_model_name_combobox = ctk.CTkComboBox(
        self.embeddings_config_tab, 
        variable=self.embedding_model_name_var, 
        font=("Microsoft YaHei", 12),
        values=["请先获取可用模型"],  # 提示用户先获取模型
        state="normal"  # 允许手动输入
    )
    self.embedding_model_name_combobox.grid(row=3, column=1, padx=5, pady=5, sticky="nsew")

    # 5) Retrieval Top-K
    create_label_with_help(self, parent=self.embeddings_config_tab, label_text="检索数量:", tooltip_key="embedding_retrieval_k", row=4, column=0, font=("Microsoft YaHei", 12))
    emb_retrieval_k_entry = ctk.CTkEntry(self.embeddings_config_tab, textvariable=self.embedding_retrieval_k_var, font=("Microsoft YaHei", 12))
    emb_retrieval_k_entry.grid(row=4, column=1, padx=5, pady=5, sticky="nsew")

    # 添加测试按钮和查看模型按钮
    btn_emb_frame = ctk.CTkFrame(self.embeddings_config_tab)
    btn_emb_frame.grid(row=5, column=0, columnspan=2, padx=5, pady=5, sticky="ew")
    btn_emb_frame.columnconfigure(0, weight=1)
    btn_emb_frame.columnconfigure(1, weight=1)
    
    test_btn = ctk.CTkButton(
        btn_emb_frame, 
        text="测试配置", 
        command=self.test_embedding_config, 
        font=("Microsoft YaHei", 12)
    )
    test_btn.grid(row=0, column=0, padx=2, pady=2, sticky="ew")
    
    fetch_emb_models_btn = ctk.CTkButton(
        btn_emb_frame,
        text="查看可用模型",
        command=self.fetch_available_embedding_models,
        font=("Microsoft YaHei", 12),
        fg_color="#2E8B57"
    )
    fetch_emb_models_btn.grid(row=0, column=1, padx=2, pady=2, sticky="ew")

def load_config_btn(self):
    """简化的配置加载"""
    cfg = load_config(self.config_file)
    if cfg:
        # 加载LLM配置
        llm_config = cfg.get("llm_config", {})
        self.api_key_var.set(llm_config.get("api_key", ""))
        self.base_url_var.set(llm_config.get("base_url", "https://api.openai.com/v1"))
        self.model_name_var.set(llm_config.get("model_name", ""))
        self.temperature_var.set(llm_config.get("temperature", 0.7))
        self.max_tokens_var.set(llm_config.get("max_tokens", 8192))
        self.timeout_var.set(llm_config.get("timeout", 600))
        self.interface_format_var.set(llm_config.get("interface_format", "OpenAI"))
        
        # 加载Embedding配置
        embedding_config = cfg.get("embedding_config", {})
        self.embedding_api_key_var.set(embedding_config.get("api_key", ""))
        self.embedding_url_var.set(embedding_config.get("base_url", "https://api.openai.com/v1"))
        self.embedding_model_name_var.set(embedding_config.get("model_name", ""))
        self.embedding_retrieval_k_var.set(str(embedding_config.get("retrieval_k", 4)))
        self.embedding_interface_format_var.set(embedding_config.get("interface_format", "OpenAI"))
        
        self.log("已加载配置。")
    else:
        messagebox.showwarning("提示", "未找到或无法读取配置文件。")

def save_config_btn(self):
    """简化的配置保存"""
    llm_config = {
        "api_key": self.api_key_var.get(),
        "base_url": self.base_url_var.get(),
        "model_name": self.model_name_var.get(),
        "temperature": self.temperature_var.get(),
        "max_tokens": self.max_tokens_var.get(),
        "timeout": self.timeout_var.get(),
        "interface_format": self.interface_format_var.get()
    }
    
    embedding_config = {
        "api_key": self.embedding_api_key_var.get(),
        "base_url": self.embedding_url_var.get(),
        "model_name": self.embedding_model_name_var.get(),
        "retrieval_k": self.safe_get_int(self.embedding_retrieval_k_var, 4),
        "interface_format": self.embedding_interface_format_var.get()
    }
    
    config_data = {
        "llm_config": llm_config,
        "embedding_config": embedding_config
    }
    
    if save_config(config_data, self.config_file):
        messagebox.showinfo("提示", "配置已保存至 config.json")
        self.log("配置已保存。")
    else:
        messagebox.showerror("错误", "保存配置失败。")

def build_file_config_tab(self):
    """文件路径设置标签页"""
    for i in range(4):
        self.file_config_tab.grid_rowconfigure(i, weight=0)
    self.file_config_tab.grid_columnconfigure(0, weight=0)
    self.file_config_tab.grid_columnconfigure(1, weight=1)
    self.file_config_tab.grid_columnconfigure(2, weight=0)

    # 1) 小说保存路径
    create_label_with_help(self, parent=self.file_config_tab, label_text="小说保存路径:", tooltip_key="filepath", row=0, column=0, font=("Microsoft YaHei", 12))
    
    filepath_entry = ctk.CTkEntry(
        self.file_config_tab, 
        textvariable=self.filepath_var, 
        font=("Microsoft YaHei", 12)
    )
    filepath_entry.grid(row=0, column=1, padx=5, pady=5, sticky="nsew")
    
    browse_btn = ctk.CTkButton(
        self.file_config_tab,
        text="浏览",
        command=self.browse_folder,
        font=("Microsoft YaHei", 12),
        width=80
    )
    browse_btn.grid(row=0, column=2, padx=5, pady=5)

    # 2) WebDAV设置（如果需要的话）
    create_label_with_help(self, parent=self.file_config_tab, label_text="WebDAV地址:", tooltip_key="webdav_url", row=1, column=0, font=("Microsoft YaHei", 12))
    webdav_url_entry = ctk.CTkEntry(
        self.file_config_tab, 
        textvariable=self.webdav_url_var, 
        font=("Microsoft YaHei", 12)
    )
    webdav_url_entry.grid(row=1, column=1, columnspan=2, padx=5, pady=5, sticky="nsew")

    create_label_with_help(self, parent=self.file_config_tab, label_text="WebDAV用户名:", tooltip_key="webdav_username", row=2, column=0, font=("Microsoft YaHei", 12))
    webdav_username_entry = ctk.CTkEntry(
        self.file_config_tab, 
        textvariable=self.webdav_username_var, 
        font=("Microsoft YaHei", 12)
    )
    webdav_username_entry.grid(row=2, column=1, columnspan=2, padx=5, pady=5, sticky="nsew")

    create_label_with_help(self, parent=self.file_config_tab, label_text="WebDAV密码:", tooltip_key="webdav_password", row=3, column=0, font=("Microsoft YaHei", 12))
    webdav_password_entry = ctk.CTkEntry(
        self.file_config_tab, 
        textvariable=self.webdav_password_var, 
        font=("Microsoft YaHei", 12),
        show="*"
    )
    webdav_password_entry.grid(row=3, column=1, columnspan=2, padx=5, pady=5, sticky="nsew")