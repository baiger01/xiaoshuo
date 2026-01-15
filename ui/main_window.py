# ui/main_window.py
# -*- coding: utf-8 -*-
import os
import threading
import logging
import traceback
import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox
from .role_library import RoleLibrary
from llm_adapters import create_llm_adapter

from config_manager import load_config, save_config, test_llm_config, test_embedding_config
from utils import read_file, save_string_to_txt, clear_file_content
from tooltips import tooltips

from ui.context_menu import TextWidgetContextMenu
from ui.main_tab import build_main_tab, build_left_layout, build_right_layout
from ui.config_tab_simple import build_config_tabview, load_config_btn, save_config_btn
from ui.novel_params_tab import build_novel_params_area, build_optional_buttons_area
from ui.generation_handlers import (
    generate_novel_architecture_ui,
    generate_chapter_blueprint_ui,
    generate_chapter_draft_ui,
    finalize_chapter_ui,
    do_consistency_check,
    do_smart_fix,
    import_knowledge_handler,
    clear_vectorstore_handler,
    show_plot_arcs_ui,
    generate_batch_ui
)
from ui.setting_tab import build_setting_tab, load_novel_architecture, save_novel_architecture
from ui.directory_tab import build_directory_tab, load_chapter_blueprint, save_chapter_blueprint
from ui.character_tab import build_character_tab, load_character_state, save_character_state
from ui.summary_tab import build_summary_tab, load_global_summary, save_global_summary
from ui.chapters_tab import build_chapters_tab, refresh_chapters_list, on_chapter_selected, load_chapter_content, save_current_chapter, prev_chapter, next_chapter
from ui.other_settings import build_other_settings_tab
from ui.novel_list import NovelListManager, show_novel_list_dialog


class NovelGeneratorGUI:
    """
    小说生成器的主GUI类，包含所有的界面布局、事件处理、与后端逻辑的交互等。
    """
    def __init__(self, master):
        self.master = master
        self.master.title("AI小说生成器")
        try:
            if os.path.exists("icon.ico"):
                self.master.iconbitmap("icon.ico")
        except Exception:
            pass
        self.master.geometry("1350x840")

        # --------------- 配置文件路径 ---------------
        self.config_file = "config.json"
        self.loaded_config = load_config(self.config_file)

        if self.loaded_config:
            last_llm = next(iter(self.loaded_config["llm_configs"].values())).get("interface_format", "OpenAI")

            last_embedding = self.loaded_config.get("last_embedding_interface_format", "OpenAI")
        else:
            last_llm = "OpenAI"
            last_embedding = "OpenAI"

        # if self.loaded_config and "llm_configs" in self.loaded_config and last_llm in self.loaded_config["llm_configs"]:
        #     llm_conf = next(iter(self.loaded_config["llm_configs"]))
        # else:
        #     llm_conf = {
        #         "api_key": "",
        #         "base_url": "https://api.openai.com/v1",
        #         "model_name": "gpt-4o-mini",
        #         "temperature": 0.7,
        #         "max_tokens": 8192,
        #         "timeout": 600
        #     }
        llm_conf = next(iter(self.loaded_config["llm_configs"].values()))
        choose_configs = self.loaded_config.get("choose_configs", {})


        if self.loaded_config and "embedding_configs" in self.loaded_config and last_embedding in self.loaded_config["embedding_configs"]:
            emb_conf = self.loaded_config["embedding_configs"][last_embedding]
        else:
            emb_conf = {
                "api_key": "",
                "base_url": "https://api.openai.com/v1",
                "model_name": "text-embedding-ada-002",
                "retrieval_k": 4
            }

        # PenBo 增加代理功能支持
        proxy_url = self.loaded_config["proxy_setting"]["proxy_url"]
        proxy_port = self.loaded_config["proxy_setting"]["proxy_port"]
        if self.loaded_config["proxy_setting"]["enabled"]:
            os.environ['HTTP_PROXY'] = f"http://{proxy_url}:{proxy_port}"
            os.environ['HTTPS_PROXY'] = f"http://{proxy_url}:{proxy_port}"
        else:
            os.environ.pop('HTTP_PROXY', None)  
            os.environ.pop('HTTPS_PROXY', None)



        # -- LLM通用参数 --
        # self.llm_conf_name = next(iter(self.loaded_config["llm_configs"]))
        self.api_key_var = ctk.StringVar(value=llm_conf.get("api_key", ""))
        self.base_url_var = ctk.StringVar(value=llm_conf.get("base_url", "https://api.openai.com/v1"))
        self.interface_format_var = ctk.StringVar(value=llm_conf.get("interface_format", "OpenAI"))
        self.model_name_var = ctk.StringVar(value=llm_conf.get("model_name", "gpt-4o-mini"))
        self.temperature_var = ctk.DoubleVar(value=llm_conf.get("temperature", 0.7))
        self.max_tokens_var = ctk.IntVar(value=llm_conf.get("max_tokens", 8192))
        self.timeout_var = ctk.IntVar(value=llm_conf.get("timeout", 600))
        self.interface_config_var = ctk.StringVar(value=next(iter(self.loaded_config["llm_configs"])))



        # -- Embedding相关 --
        self.embedding_interface_format_var = ctk.StringVar(value=last_embedding)
        self.embedding_api_key_var = ctk.StringVar(value=emb_conf.get("api_key", ""))
        self.embedding_url_var = ctk.StringVar(value=emb_conf.get("base_url", "https://api.openai.com/v1"))
        self.embedding_model_name_var = ctk.StringVar(value=emb_conf.get("model_name", "text-embedding-ada-002"))
        self.embedding_retrieval_k_var = ctk.StringVar(value=str(emb_conf.get("retrieval_k", 4)))


        # -- 生成配置相关 --
        self.architecture_llm_var = ctk.StringVar(value=choose_configs.get("architecture_llm", "DeepSeek"))
        self.chapter_outline_llm_var = ctk.StringVar(value=choose_configs.get("chapter_outline_llm", "DeepSeek"))
        self.final_chapter_llm_var = ctk.StringVar(value=choose_configs.get("final_chapter_llm", "DeepSeek"))
        self.consistency_review_llm_var = ctk.StringVar(value=choose_configs.get("consistency_review_llm", "DeepSeek"))
        self.prompt_draft_llm_var = ctk.StringVar(value=choose_configs.get("prompt_draft_llm", "DeepSeek"))





        # -- 小说参数相关 --
        if self.loaded_config and "other_params" in self.loaded_config:
            op = self.loaded_config["other_params"]
            self.topic_default = op.get("topic", "")
            self.genre_var = ctk.StringVar(value=op.get("genre", "玄幻") or "玄幻")
            # 确保num_chapters和word_number有合理的默认值
            num_chapters = op.get("num_chapters", 10)
            self.num_chapters_var = ctk.StringVar(value=str(num_chapters if num_chapters > 0 else 10))
            word_number = op.get("word_number", 3000)
            self.word_number_var = ctk.StringVar(value=str(word_number if word_number > 0 else 3000))
            self.filepath_var = ctk.StringVar(value=op.get("filepath", ""))
            self.chapter_num_var = ctk.StringVar(value=str(op.get("chapter_num", "1")))
            self.characters_involved_var = ctk.StringVar(value=op.get("characters_involved", ""))
            self.key_items_var = ctk.StringVar(value=op.get("key_items", ""))
            self.scene_location_var = ctk.StringVar(value=op.get("scene_location", ""))
            self.time_constraint_var = ctk.StringVar(value=op.get("time_constraint", ""))
            self.user_guidance_default = op.get("user_guidance", "")
            self.story_template_var = ctk.StringVar(value=op.get("story_template", ""))
            self.webdav_url_var = ctk.StringVar(value=op.get("webdav_url", ""))
            self.webdav_username_var = ctk.StringVar(value=op.get("webdav_username", ""))
            self.webdav_password_var = ctk.StringVar(value=op.get("webdav_password", ""))

        else:
            self.topic_default = ""
            self.genre_var = ctk.StringVar(value="玄幻")
            self.num_chapters_var = ctk.StringVar(value="10")
            self.word_number_var = ctk.StringVar(value="3000")
            self.filepath_var = ctk.StringVar(value="")
            self.chapter_num_var = ctk.StringVar(value="1")
            self.characters_involved_var = ctk.StringVar(value="")
            self.key_items_var = ctk.StringVar(value="")
            self.scene_location_var = ctk.StringVar(value="")
            self.time_constraint_var = ctk.StringVar(value="")
            self.user_guidance_default = ""
            self.story_template_var = ctk.StringVar(value="")

        # --------------- 小说列表管理器 ---------------
        self.novel_manager = NovelListManager(self.master, self.on_novel_selected)
        self.current_novel_name = ctk.StringVar(value="未选择小说")

        # --------------- 顶部工具栏 ---------------
        self.toolbar = ctk.CTkFrame(self.master, height=40)
        self.toolbar.pack(fill="x", padx=5, pady=5)
        
        # 小说列表按钮
        self.novel_list_btn = ctk.CTkButton(
            self.toolbar,
            text="📚 小说列表",
            command=self.show_novel_list,
            font=("Microsoft YaHei", 12),
            fg_color="#4169E1",
            width=120
        )
        self.novel_list_btn.pack(side="left", padx=5)
        
        # 当前小说显示
        self.current_novel_label = ctk.CTkLabel(
            self.toolbar,
            textvariable=self.current_novel_name,
            font=("Microsoft YaHei", 12, "bold")
        )
        self.current_novel_label.pack(side="left", padx=20)
        
        # 新建小说按钮
        self.new_novel_btn = ctk.CTkButton(
            self.toolbar,
            text="➕ 新建小说",
            command=self.create_new_novel,
            font=("Microsoft YaHei", 12),
            fg_color="#2E8B57",
            width=100
        )
        self.new_novel_btn.pack(side="left", padx=5)

        # --------------- 整体Tab布局 ---------------
        self.tabview = ctk.CTkTabview(self.master)
        self.tabview.pack(fill="both", expand=True)

        # 创建各个标签页
        build_main_tab(self)
        build_config_tabview(self)
        build_novel_params_area(self, start_row=1)
        build_optional_buttons_area(self, start_row=2)
        build_setting_tab(self)
        build_directory_tab(self)
        build_character_tab(self)
        build_summary_tab(self)
        build_chapters_tab(self)
        build_other_settings_tab(self)


    # ----------------- 通用辅助函数 -----------------
    def show_tooltip(self, key: str):
        info_text = tooltips.get(key, "暂无说明")
        messagebox.showinfo("参数说明", info_text)

    def show_novel_list(self):
        """显示小说列表对话框"""
        show_novel_list_dialog(self.master, self.novel_manager, self.on_novel_selected)
    
    def create_new_novel(self):
        """创建新小说"""
        from ui.novel_list import show_create_novel_dialog
        show_create_novel_dialog(self.master, self.novel_manager, self._on_novel_created)
    
    def _on_novel_created(self):
        """新小说创建后的回调"""
        # 刷新小说列表
        self.safe_log("✅ 新小说创建成功")
    
    def on_novel_selected(self, novel_path, novel_info):
        """选择小说后的回调"""
        try:
            # 更新保存路径
            self.filepath_var.set(novel_path)
            
            # 更新当前小说名称显示
            novel_name = novel_info.get('name', os.path.basename(novel_path))
            self.current_novel_name.set(f"📖 当前: {novel_name}")
            
            # 更新主题
            topic = novel_info.get('topic', '')
            if topic:
                self.topic_text.delete("0.0", "end")
                self.topic_text.insert("0.0", topic)
            
            # 更新类型
            genre = novel_info.get('genre', '')
            if genre:
                self.genre_var.set(genre)
            
            # 自动获取章节号
            self.auto_get_chapter_num()
            
            # 加载小说相关文件
            self._load_novel_files(novel_path)
            
            self.safe_log(f"✅ 已加载小说: {novel_name}")
            self.safe_log(f"📁 路径: {novel_path}")
            
        except Exception as e:
            self.safe_log(f"❌ 加载小说失败: {str(e)}")
    
    def _load_novel_files(self, novel_path):
        """加载小说相关文件"""
        try:
            # 加载小说架构
            arch_file = os.path.join(novel_path, "novel_architecture.txt")
            if os.path.exists(arch_file):
                arch_content = read_file(arch_file)
                if arch_content and hasattr(self, 'setting_text'):
                    self.setting_text.delete("0.0", "end")
                    self.setting_text.insert("0.0", arch_content)
            
            # 加载章节蓝图
            dir_file = os.path.join(novel_path, "novel_directory.txt")
            if os.path.exists(dir_file):
                dir_content = read_file(dir_file)
                if dir_content and hasattr(self, 'directory_text'):
                    self.directory_text.delete("0.0", "end")
                    self.directory_text.insert("0.0", dir_content)
            
            # 加载角色状态
            char_file = os.path.join(novel_path, "character_state.txt")
            if os.path.exists(char_file):
                char_content = read_file(char_file)
                if char_content and hasattr(self, 'character_text'):
                    self.character_text.delete("0.0", "end")
                    self.character_text.insert("0.0", char_content)
            
            # 加载全局总结
            summary_file = os.path.join(novel_path, "global_summary.txt")
            if os.path.exists(summary_file):
                summary_content = read_file(summary_file)
                if summary_content and hasattr(self, 'summary_text'):
                    self.summary_text.delete("0.0", "end")
                    self.summary_text.insert("0.0", summary_content)
            
            # 刷新章节列表
            if hasattr(self, 'refresh_chapters_list'):
                self.refresh_chapters_list()
                
        except Exception as e:
            self.safe_log(f"⚠️ 加载部分文件失败: {str(e)}")

    def safe_get_int(self, var, default=1):
        try:
            val_str = str(var.get()).strip()
            return int(val_str)
        except:
            var.set(str(default))
            return default

    def log(self, message: str):
        self.log_text.configure(state="normal")
        self.log_text.insert("end", message + "\n")
        self.log_text.see("end")
        self.log_text.configure(state="disabled")

    def safe_log(self, message: str):
        self.master.after(0, lambda: self.log(message))
    
    def log_prompt(self, prompt: str, title: str = "Prompt"):
        """记录Prompt到日志（可折叠显示）"""
        separator = "=" * 50
        log_message = f"\n{separator}\n📤 {title}\n{separator}\n{prompt[:500]}{'...(已截断)' if len(prompt) > 500 else ''}\n{separator}\n"
        self.safe_log(log_message)
    
    def log_response(self, response: str, title: str = "Response"):
        """记录AI响应到日志"""
        separator = "-" * 50
        log_message = f"\n{separator}\n📥 {title}\n{separator}\n{response[:300]}{'...(已截断)' if len(response) > 300 else ''}\n{separator}\n"
        self.safe_log(log_message)
    
    def stream_write(self, text: str, clear: bool = False):
        """流式输出到本章内容框"""
        def update():
            if hasattr(self, 'chapter_result'):
                if clear:
                    self.chapter_result.delete("0.0", "end")
                self.chapter_result.insert("end", text)
                self.chapter_result.see("end")
                # 更新字数
                content = self.chapter_result.get("0.0", "end")
                count = len(content) - 1
                self.chapter_label.configure(text=f"📝 本章内容（可编辑）  字数：{count}")
        self.master.after(0, update)
    
    def stream_clear(self):
        """清空本章内容框"""
        def update():
            if hasattr(self, 'chapter_result'):
                self.chapter_result.delete("0.0", "end")
                self.chapter_label.configure(text=f"📝 本章内容（可编辑）  字数：0")
        self.master.after(0, update)
    
    def stream_append(self, text: str):
        """追加文本到本章内容框（用于流式生成）"""
        def update():
            try:
                if hasattr(self, 'chapter_result'):
                    self.chapter_result.insert("end", text)
                    self.chapter_result.see("end")
                    # 更新字数
                    content = self.chapter_result.get("0.0", "end")
                    count = len(content) - 1
                    self.chapter_label.configure(text=f"📝 本章内容（可编辑）  字数：{count}")
            except Exception as e:
                print(f"❌ stream_append更新UI失败: {e}")
        self.master.after(0, update)

    def disable_button_safe(self, btn):
        self.master.after(0, lambda: btn.configure(state="disabled"))

    def enable_button_safe(self, btn):
        self.master.after(0, lambda: btn.configure(state="normal"))

    def handle_exception(self, context: str):
        full_message = f"{context}\n{traceback.format_exc()}"
        logging.error(full_message)
        self.safe_log(full_message)

    def show_chapter_in_textbox(self, text: str):
        self.chapter_result.delete("0.0", "end")
        self.chapter_result.insert("0.0", text)
        self.chapter_result.see("end")
    
    def test_llm_config(self):
        """
        测试当前的LLM配置是否可用
        """
        interface_format = self.interface_format_var.get().strip()
        api_key = self.api_key_var.get().strip()
        base_url = self.base_url_var.get().strip()
        model_name = self.model_name_var.get().strip()
        temperature = self.temperature_var.get()
        max_tokens = self.max_tokens_var.get()
        timeout = self.timeout_var.get()

        test_llm_config(
            interface_format=interface_format,
            api_key=api_key,
            base_url=base_url,
            model_name=model_name,
            temperature=temperature,
            max_tokens=max_tokens,
            timeout=timeout,
            log_func=self.safe_log,
            handle_exception_func=self.handle_exception
        )

    def test_embedding_config(self):
        """
        测试当前的Embedding配置是否可用
        """
        api_key = self.embedding_api_key_var.get().strip()
        base_url = self.embedding_url_var.get().strip()
        interface_format = self.embedding_interface_format_var.get().strip()
        model_name = self.embedding_model_name_var.get().strip()

        test_embedding_config(
            api_key=api_key,
            base_url=base_url,
            interface_format=interface_format,
            model_name=model_name,
            log_func=self.safe_log,
            handle_exception_func=self.handle_exception
        )
    
    def fetch_available_models(self):
        """
        获取当前配置的API可用模型列表
        """
        def task():
            try:
                from model_fetcher import fetch_models
                
                self.safe_log("正在获取可用模型列表...")
                
                interface_format = self.interface_format_var.get().strip()
                api_key = self.api_key_var.get().strip()
                base_url = self.base_url_var.get().strip()
                
                if not api_key:
                    self.safe_log("❌ 请先配置API Key")
                    return
                
                if not base_url:
                    self.safe_log("❌ 请先配置Base URL")
                    return
                
                models = fetch_models(interface_format, api_key, base_url, timeout=30)
                
                if models:
                    self.safe_log(f"✅ 成功获取 {len(models)} 个可用模型:")
                    for i, model in enumerate(models, 1):
                        self.safe_log(f"  {i}. {model}")
                    
                    # 更新下拉框选项
                    self.master.after(0, lambda: self._update_model_combobox(models))
                    
                    # 弹出选择窗口
                    self.master.after(0, lambda: self._show_model_selection_dialog(models))
                else:
                    self.safe_log("⚠️ 未找到可用模型")
                    
            except Exception as e:
                self.safe_log(f"❌ 获取模型列表失败: {str(e)}")
                self.handle_exception("获取模型列表时出错")
        
        threading.Thread(target=task, daemon=True).start()
    
    def fetch_available_embedding_models(self):
        """
        获取当前配置的Embedding API可用模型列表
        """
        def task():
            try:
                from model_fetcher import fetch_embedding_models
                
                self.safe_log("正在获取可用Embedding模型列表...")
                
                interface_format = self.embedding_interface_format_var.get().strip()
                api_key = self.embedding_api_key_var.get().strip()
                base_url = self.embedding_url_var.get().strip()
                
                if not api_key and interface_format.lower() != "ollama":
                    self.safe_log("❌ 请先配置Embedding API Key")
                    return
                
                if not base_url:
                    self.safe_log("❌ 请先配置Embedding Base URL")
                    return
                
                models = fetch_embedding_models(interface_format, api_key, base_url, timeout=30)
                
                if models:
                    self.safe_log(f"✅ 成功获取 {len(models)} 个可用Embedding模型:")
                    for i, model in enumerate(models, 1):
                        self.safe_log(f"  {i}. {model}")
                    
                    # 更新下拉框选项
                    self.master.after(0, lambda: self._update_embedding_model_combobox(models))
                    
                    # 弹出选择窗口
                    self.master.after(0, lambda: self._show_embedding_model_selection_dialog(models))
                else:
                    self.safe_log("⚠️ 未找到可用Embedding模型")
                    
            except Exception as e:
                self.safe_log(f"❌ 获取Embedding模型列表失败: {str(e)}")
                self.handle_exception("获取Embedding模型列表时出错")
        
        threading.Thread(target=task, daemon=True).start()
    
    def _update_model_combobox(self, models):
        """
        更新LLM模型下拉框的选项
        """
        try:
            self.safe_log(f"🔄 正在更新模型下拉框...")
            if hasattr(self, 'model_name_combobox'):
                self.safe_log(f"✅ 找到模型下拉框控件")
                self.model_name_combobox.configure(values=models)
                self.safe_log(f"✅ 已更新模型下拉框，共 {len(models)} 个选项")
                # 显示前几个模型作为确认
                preview = models[:3] if len(models) > 3 else models
                self.safe_log(f"📋 下拉框选项预览: {', '.join(preview)}")
            else:
                self.safe_log(f"❌ 未找到模型下拉框控件 (model_name_combobox)")
                # 列出所有可用属性进行调试
                attrs = [attr for attr in dir(self) if 'model' in attr.lower()]
                self.safe_log(f"🔍 可用的模型相关属性: {attrs}")
        except Exception as e:
            self.safe_log(f"❌ 更新模型下拉框失败: {str(e)}")
            import traceback
            self.safe_log(f"🐛 详细错误: {traceback.format_exc()}")
    
    def _update_embedding_model_combobox(self, models):
        """
        更新Embedding模型下拉框的选项
        """
        try:
            self.safe_log(f"🔄 正在更新Embedding模型下拉框...")
            if hasattr(self, 'embedding_model_name_combobox'):
                self.safe_log(f"✅ 找到Embedding模型下拉框控件")
                self.embedding_model_name_combobox.configure(values=models)
                self.safe_log(f"✅ 已更新Embedding模型下拉框，共 {len(models)} 个选项")
                # 显示前几个模型作为确认
                preview = models[:3] if len(models) > 3 else models
                self.safe_log(f"📋 下拉框选项预览: {', '.join(preview)}")
            else:
                self.safe_log(f"❌ 未找到Embedding模型下拉框控件 (embedding_model_name_combobox)")
                # 列出所有可用属性进行调试
                attrs = [attr for attr in dir(self) if 'embedding' in attr.lower() and 'model' in attr.lower()]
                self.safe_log(f"🔍 可用的Embedding模型相关属性: {attrs}")
        except Exception as e:
            self.safe_log(f"❌ 更新Embedding模型下拉框失败: {str(e)}")
            import traceback
            self.safe_log(f"🐛 详细错误: {traceback.format_exc()}")
    
    def _show_model_selection_dialog(self, models):
        """
        显示模型选择对话框
        """
        dialog = ctk.CTkToplevel(self.master)
        dialog.title("选择模型")
        dialog.geometry("500x650")
        dialog.transient(self.master)
        dialog.grab_set()
        
        # 标题
        title_label = ctk.CTkLabel(
            dialog, 
            text=f"找到 {len(models)} 个可用模型，请选择:",
            font=("Microsoft YaHei", 14, "bold")
        )
        title_label.pack(pady=10)
        
        # 当前模型显示
        current_model_label = ctk.CTkLabel(
            dialog,
            text=f"当前模型: {self.model_name_var.get()}",
            font=("Microsoft YaHei", 11),
            text_color="gray"
        )
        current_model_label.pack(pady=5)
        
        # 搜索框
        search_var = ctk.StringVar()
        search_entry = ctk.CTkEntry(
            dialog,
            textvariable=search_var,
            placeholder_text="搜索模型...",
            font=("Microsoft YaHei", 12)
        )
        search_entry.pack(fill="x", padx=20, pady=5)
        
        # 滚动列表
        scroll_frame = ctk.CTkScrollableFrame(dialog)
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # 存储按钮引用
        model_buttons = []
        
        def filter_models(*args):
            search_text = search_var.get().lower()
            for btn, model in model_buttons:
                if search_text in model.lower():
                    btn.pack(fill="x", pady=2)
                else:
                    btn.pack_forget()
        
        def select_model(model_name):
            # 更新界面变量
            self.model_name_var.set(model_name)
            
            # 更新配置并保存
            try:
                config = load_config(self.config_file) or {}
                
                # 获取当前LLM配置名称
                current_llm_config = self.interface_config_var.get()
                
                # 确保llm_configs存在
                if "llm_configs" not in config:
                    config["llm_configs"] = {}
                
                # 确保当前配置存在
                if current_llm_config not in config["llm_configs"]:
                    config["llm_configs"][current_llm_config] = {}
                
                # 更新模型名称
                config["llm_configs"][current_llm_config]["model_name"] = model_name
                
                # 保存配置
                save_config(config, self.config_file)
                
                self.safe_log(f"✅ 已选择并保存模型: {model_name}")
                
            except Exception as e:
                self.safe_log(f"❌ 保存配置失败: {str(e)}")
            
            dialog.destroy()
        
        # 创建模型按钮
        current_model = self.model_name_var.get()
        for model in models:
            # 如果是当前模型，使用不同颜色
            if model == current_model:
                btn = ctk.CTkButton(
                    scroll_frame,
                    text=f"✓ {model} (当前)",
                    command=lambda m=model: select_model(m),
                    font=("Microsoft YaHei", 11),
                    anchor="w",
                    fg_color="green"
                )
            else:
                btn = ctk.CTkButton(
                    scroll_frame,
                    text=model,
                    command=lambda m=model: select_model(m),
                    font=("Microsoft YaHei", 11),
                    anchor="w"
                )
            btn.pack(fill="x", pady=2)
            model_buttons.append((btn, model))
        
        # 绑定搜索事件
        search_var.trace("w", filter_models)
        
        # 底部按钮框架
        btn_frame = ctk.CTkFrame(dialog)
        btn_frame.pack(fill="x", padx=20, pady=10)
        
        # 关闭按钮
        close_btn = ctk.CTkButton(
            btn_frame,
            text="取消",
            command=dialog.destroy,
            font=("Microsoft YaHei", 12)
        )
        close_btn.pack(side="right", padx=5)
    
    def _show_embedding_model_selection_dialog(self, models):
        """
        显示Embedding模型选择对话框
        """
        dialog = ctk.CTkToplevel(self.master)
        dialog.title("选择Embedding模型")
        dialog.geometry("500x650")
        dialog.transient(self.master)
        dialog.grab_set()
        
        # 标题
        title_label = ctk.CTkLabel(
            dialog, 
            text=f"找到 {len(models)} 个可用Embedding模型，请选择:",
            font=("Microsoft YaHei", 14, "bold")
        )
        title_label.pack(pady=10)
        
        # 当前模型显示
        current_model_label = ctk.CTkLabel(
            dialog,
            text=f"当前模型: {self.embedding_model_name_var.get()}",
            font=("Microsoft YaHei", 11),
            text_color="gray"
        )
        current_model_label.pack(pady=5)
        
        # 搜索框
        search_var = ctk.StringVar()
        search_entry = ctk.CTkEntry(
            dialog,
            textvariable=search_var,
            placeholder_text="搜索模型...",
            font=("Microsoft YaHei", 12)
        )
        search_entry.pack(fill="x", padx=20, pady=5)
        
        # 滚动列表
        scroll_frame = ctk.CTkScrollableFrame(dialog)
        scroll_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        # 存储按钮引用
        model_buttons = []
        
        def filter_models(*args):
            search_text = search_var.get().lower()
            for btn, model in model_buttons:
                if search_text in model.lower():
                    btn.pack(fill="x", pady=2)
                else:
                    btn.pack_forget()
        
        def select_model(model_name):
            # 更新界面变量
            self.embedding_model_name_var.set(model_name)
            
            # 更新配置并保存
            try:
                config = load_config(self.config_file) or {}
                
                # 获取当前Embedding接口格式
                current_interface = self.embedding_interface_format_var.get()
                
                # 确保embedding_configs存在
                if "embedding_configs" not in config:
                    config["embedding_configs"] = {}
                
                # 确保当前配置存在
                if current_interface not in config["embedding_configs"]:
                    config["embedding_configs"][current_interface] = {}
                
                # 更新模型名称
                config["embedding_configs"][current_interface]["model_name"] = model_name
                
                # 保存配置
                save_config(config, self.config_file)
                
                self.safe_log(f"✅ 已选择并保存Embedding模型: {model_name}")
                
            except Exception as e:
                self.safe_log(f"❌ 保存配置失败: {str(e)}")
            
            dialog.destroy()
        
        # 创建模型按钮
        current_model = self.embedding_model_name_var.get()
        for model in models:
            # 如果是当前模型，使用不同颜色
            if model == current_model:
                btn = ctk.CTkButton(
                    scroll_frame,
                    text=f"✓ {model} (当前)",
                    command=lambda m=model: select_model(m),
                    font=("Microsoft YaHei", 11),
                    anchor="w",
                    fg_color="green"
                )
            else:
                btn = ctk.CTkButton(
                    scroll_frame,
                    text=model,
                    command=lambda m=model: select_model(m),
                    font=("Microsoft YaHei", 11),
                    anchor="w"
                )
            btn.pack(fill="x", pady=2)
            model_buttons.append((btn, model))
        
        # 绑定搜索事件
        search_var.trace("w", filter_models)
        
        # 底部按钮框架
        btn_frame = ctk.CTkFrame(dialog)
        btn_frame.pack(fill="x", padx=20, pady=10)
        
        # 关闭按钮
        close_btn = ctk.CTkButton(
            btn_frame,
            text="取消",
            command=dialog.destroy,
            font=("Microsoft YaHei", 12)
        )
        close_btn.pack(side="right", padx=5)
    
    def generate_ai_topic(self):
        """AI自动生成小说主题"""
        def task():
            try:
                from llm_adapters import create_llm_adapter
                
                self.safe_log("正在AI生成小说主题...")
                
                # 获取当前配置
                interface_format = self.interface_format_var.get().strip()
                api_key = self.api_key_var.get().strip()
                base_url = self.base_url_var.get().strip()
                model_name = self.model_name_var.get().strip()
                
                # 详细的配置检查
                self.safe_log(f"🔧 配置检查:")
                self.safe_log(f"  接口格式: {interface_format}")
                self.safe_log(f"  模型名称: {model_name}")
                self.safe_log(f"  接口地址: {base_url}")
                self.safe_log(f"  API Key: {'已配置' if api_key else '未配置'}")
                
                if not api_key:
                    self.safe_log("❌ 请先配置API Key")
                    return
                    
                if not model_name:
                    self.safe_log("❌ 请先配置模型名称")
                    return
                    
                if not base_url:
                    self.safe_log("❌ 请先配置接口地址")
                    return
                
                # 获取当前选择的类型
                genre = self.genre_var.get().strip()
                genre_hint = f"类型为{genre}的" if genre else ""
                self.safe_log(f"📚 小说类型: {genre if genre else '未指定'}")
                
                # 创建LLM适配器
                self.safe_log("🔗 正在创建LLM适配器...")
                llm_adapter = create_llm_adapter(
                    interface_format=interface_format,
                    base_url=base_url,
                    model_name=model_name,
                    api_key=api_key,
                    temperature=0.8,  # 提高创造性
                    max_tokens=500,
                    timeout=30
                )
                self.safe_log("✅ LLM适配器创建成功")
                
                # 生成主题的提示词
                prompt = f"""请为我生成一个{genre_hint}小说主题。要求：
1. 主题要新颖有趣，具有吸引力
2. 包含核心冲突和故事背景
3. 字数控制在100-200字
4. 直接输出主题内容，不要额外说明

示例格式：
在未来世界，人类通过基因改造获得了超能力，但代价是寿命大幅缩短。主角是一名基因修复师，意外发现了延长寿命的秘密，却卷入了政府与反抗军的斗争中。他必须在拯救人类和保护自己之间做出选择。"""
                
                self.safe_log("📝 正在调用AI生成主题...")
                
                # 调用LLM生成主题
                topic = llm_adapter.invoke(prompt).strip()
                
                self.safe_log(f"📤 AI返回内容长度: {len(topic) if topic else 0}")
                
                if topic and len(topic) > 10:  # 确保返回的内容有意义
                    # 更新主题文本框
                    self.master.after(0, lambda: self._update_topic_text(topic))
                    self.safe_log(f"✅ AI主题生成完成")
                    self.safe_log(f"📖 生成的主题: {topic[:100]}...")
                else:
                    self.safe_log("⚠️ AI返回内容为空或过短，请重试")
                    if topic:
                        self.safe_log(f"🔍 返回内容: '{topic}'")
                    
            except Exception as e:
                self.safe_log(f"❌ AI主题生成失败: {str(e)}")
                import traceback
                error_details = traceback.format_exc()
                self.safe_log(f"🐛 详细错误: {error_details}")
                
                # 常见错误的解决建议
                if "timeout" in str(e).lower():
                    self.safe_log("💡 建议: 网络超时，请检查网络连接或增加超时时间")
                elif "401" in str(e) or "unauthorized" in str(e).lower():
                    self.safe_log("💡 建议: API Key无效，请检查API Key配置")
                elif "404" in str(e) or "not found" in str(e).lower():
                    self.safe_log("💡 建议: 接口地址错误或模型不存在，请检查配置")
                elif "connection" in str(e).lower():
                    self.safe_log("💡 建议: 网络连接问题，请检查网络或代理设置")
        
        threading.Thread(target=task, daemon=True).start()
    
    def polish_ai_topic(self):
        """AI润色小说主题"""
        current_topic = self.topic_text.get("0.0", "end").strip()
        
        if not current_topic:
            messagebox.showwarning("提示", "请先输入或生成主题内容")
            return
        
        def task():
            try:
                from llm_adapters import create_llm_adapter
                
                self.safe_log("正在AI润色小说主题...")
                
                # 获取当前配置
                interface_format = self.interface_format_var.get().strip()
                api_key = self.api_key_var.get().strip()
                base_url = self.base_url_var.get().strip()
                model_name = self.model_name_var.get().strip()
                
                if not api_key or not model_name:
                    self.safe_log("❌ 请先配置API Key和模型")
                    return
                
                # 获取当前选择的类型
                genre = self.genre_var.get().strip()
                
                # 创建LLM适配器
                llm_adapter = create_llm_adapter(
                    interface_format=interface_format,
                    base_url=base_url,
                    model_name=model_name,
                    api_key=api_key,
                    temperature=0.7,
                    max_tokens=800,
                    timeout=60
                )
                
                # 专业的润色提示词
                polish_prompt = f"""作为专业的小说策划师，请对以下{genre}小说主题进行深度润色和优化：

原始主题：
{current_topic}

润色要求：
1. **故事核心**：强化核心冲突和戏剧张力
2. **人物设定**：丰富主角的动机和成长弧线
3. **世界观**：完善背景设定的独特性和吸引力
4. **情节钩子**：增加引人入胜的开篇和悬念点
5. **商业价值**：提升读者代入感和市场吸引力
6. **文字表达**：使用更精准、有感染力的描述

请输出润色后的主题（200-300字），要求：
- 保持原有故事内核
- 增强戏剧冲突
- 丰富细节描述
- 提升文学性和商业性
- 直接输出润色结果，无需额外说明"""
                
                # 调用LLM进行润色
                polished_topic = llm_adapter.invoke(polish_prompt).strip()
                
                if polished_topic:
                    # 弹窗显示润色结果
                    self.master.after(0, lambda: self._show_polish_dialog(current_topic, polished_topic, llm_adapter))
                    self.safe_log(f"✅ AI主题润色完成")
                else:
                    self.safe_log("⚠️ AI主题润色失败，请重试")
                    
            except Exception as e:
                self.safe_log(f"❌ AI主题润色失败: {str(e)}")
                import traceback
                self.safe_log(f"🐛 详细错误: {traceback.format_exc()}")
        
        threading.Thread(target=task, daemon=True).start()
    
    def _show_polish_dialog(self, original_topic, polished_topic, llm_adapter):
        """显示润色结果对话框"""
        dialog = ctk.CTkToplevel(self.master)
        dialog.title("AI主题润色结果")
        dialog.geometry("800x700")
        dialog.transient(self.master)
        dialog.grab_set()
        
        # 主容器
        main_frame = ctk.CTkFrame(dialog)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        # 标题
        title_label = ctk.CTkLabel(
            main_frame, 
            text="🎨 AI主题润色结果对比",
            font=("Microsoft YaHei", 16, "bold")
        )
        title_label.grid(row=0, column=0, pady=10)
        
        # 原始主题
        original_label = ctk.CTkLabel(
            main_frame, 
            text="📝 原始主题:",
            font=("Microsoft YaHei", 12, "bold")
        )
        original_label.grid(row=1, column=0, sticky="w", pady=(10,5))
        
        original_text = ctk.CTkTextbox(
            main_frame, 
            height=120,
            font=("Microsoft YaHei", 11)
        )
        original_text.grid(row=2, column=0, sticky="ew", pady=(0,10))
        original_text.insert("0.0", original_topic)
        original_text.configure(state="disabled")
        
        # 润色后主题
        polished_label = ctk.CTkLabel(
            main_frame, 
            text="✨ 润色后主题:",
            font=("Microsoft YaHei", 12, "bold")
        )
        polished_label.grid(row=3, column=0, sticky="w", pady=(10,5))
        
        polished_text = ctk.CTkTextbox(
            main_frame, 
            height=120,
            font=("Microsoft YaHei", 11)
        )
        polished_text.grid(row=4, column=0, sticky="ew", pady=(0,10))
        polished_text.insert("0.0", polished_topic)
        
        # 修改意见输入框
        feedback_label = ctk.CTkLabel(
            main_frame, 
            text="💡 修改意见（可选，输入后点击二次润色）:",
            font=("Microsoft YaHei", 12, "bold")
        )
        feedback_label.grid(row=5, column=0, sticky="w", pady=(10,5))
        
        feedback_text = ctk.CTkTextbox(
            main_frame, 
            height=80,
            font=("Microsoft YaHei", 11)
        )
        feedback_text.grid(row=6, column=0, sticky="ew", pady=(0,10))
        
        # 按钮区域
        button_frame = ctk.CTkFrame(main_frame)
        button_frame.grid(row=7, column=0, sticky="ew", pady=10)
        button_frame.columnconfigure((0,1,2,3), weight=1)
        
        # 采用润色结果按钮
        def accept_polish():
            current_polished = polished_text.get("0.0", "end").strip()
            self.topic_text.delete("0.0", "end")
            self.topic_text.insert("0.0", current_polished)
            self.safe_log("✅ 已采用润色后的主题")
            dialog.destroy()
        
        accept_btn = ctk.CTkButton(
            button_frame,
            text="✅ 采用润色",
            command=accept_polish,
            font=("Microsoft YaHei", 12),
            fg_color="#2E8B57"
        )
        accept_btn.grid(row=0, column=0, padx=5, pady=5, sticky="ew")
        
        # 二次润色按钮
        def second_polish():
            feedback = feedback_text.get("0.0", "end").strip()
            current_polished = polished_text.get("0.0", "end").strip()
            
            if not feedback:
                messagebox.showwarning("提示", "请先输入修改意见")
                return
            
            def polish_task():
                try:
                    self.safe_log("🔄 正在进行二次润色...")
                    
                    # 二次润色提示词
                    second_polish_prompt = f"""请根据用户的修改意见，对润色后的主题进行进一步优化：

当前润色版本：
{current_polished}

用户修改意见：
{feedback}

请根据用户意见进行针对性调整，直接输出最终优化版本，不要添加任何说明："""
                    
                    final_polished = llm_adapter.invoke(second_polish_prompt).strip()
                    
                    if final_polished and len(final_polished) > 10:
                        # 更新润色文本框
                        def update_ui():
                            polished_text.configure(state="normal")
                            polished_text.delete("0.0", "end")
                            polished_text.insert("0.0", final_polished)
                            feedback_text.delete("0.0", "end")
                        
                        dialog.after(0, update_ui)
                        self.safe_log("✅ 二次润色完成")
                    else:
                        self.safe_log("❌ 二次润色返回内容为空")
                        
                except Exception as e:
                    self.safe_log(f"❌ 二次润色失败: {str(e)}")
                    import traceback
                    self.safe_log(f"🐛 详细错误: {traceback.format_exc()}")
            
            threading.Thread(target=polish_task, daemon=True).start()
        
        second_polish_btn = ctk.CTkButton(
            button_frame,
            text="🔄 二次润色",
            command=second_polish,
            font=("Microsoft YaHei", 12),
            fg_color="#9932CC"
        )
        second_polish_btn.grid(row=0, column=1, padx=5, pady=5, sticky="ew")
        
        # 保持原文按钮
        def keep_original():
            self.safe_log("📝 保持原始主题不变")
            dialog.destroy()
        
        keep_btn = ctk.CTkButton(
            button_frame,
            text="📝 保持原文",
            command=keep_original,
            font=("Microsoft YaHei", 12),
            fg_color="gray"
        )
        keep_btn.grid(row=0, column=2, padx=5, pady=5, sticky="ew")
        
        # 关闭按钮
        close_btn = ctk.CTkButton(
            button_frame,
            text="❌ 关闭",
            command=dialog.destroy,
            font=("Microsoft YaHei", 12)
        )
        close_btn.grid(row=0, column=3, padx=5, pady=5, sticky="ew")
    
    def auto_get_chapter_num(self):
        """自动获取当前应该写的章节号"""
        try:
            filepath = self.filepath_var.get().strip()
            if not filepath:
                self.safe_log("❌ 请先设置保存路径")
                return
            
            chapters_dir = os.path.join(filepath, "chapters")
            
            if not os.path.exists(chapters_dir):
                # 如果chapters目录不存在，说明是新项目，从第1章开始
                self.chapter_num_var.set("1")
                self.safe_log("✅ 检测到新项目，设置为第1章")
                return
            
            # 扫描已存在的章节文件
            existing_chapters = []
            for filename in os.listdir(chapters_dir):
                if filename.startswith("chapter_") and filename.endswith(".txt"):
                    try:
                        # 提取章节号
                        chapter_num = int(filename.replace("chapter_", "").replace(".txt", ""))
                        
                        # 检查文件是否有内容
                        chapter_file = os.path.join(chapters_dir, filename)
                        if os.path.getsize(chapter_file) > 100:  # 文件大于100字节才算有效章节
                            existing_chapters.append(chapter_num)
                    except ValueError:
                        continue
            
            if existing_chapters:
                # 找到最大章节号，下一章就是要写的章节
                max_chapter = max(existing_chapters)
                next_chapter = max_chapter + 1
                self.chapter_num_var.set(str(next_chapter))
                self.safe_log(f"✅ 检测到已有{len(existing_chapters)}章，当前应写第{next_chapter}章")
            else:
                # 没有有效章节，从第1章开始
                self.chapter_num_var.set("1")
                self.safe_log("✅ 未检测到有效章节，设置为第1章")
                
        except Exception as e:
            self.safe_log(f"❌ 自动获取章节号失败: {str(e)}")
            # 出错时默认设置为第1章
            self.chapter_num_var.set("1")

    def show_character_import_window(self):
        """显示角色导入窗口"""
        import_window = ctk.CTkToplevel(self.master)
        import_window.title("导入角色信息")
        import_window.geometry("600x500")
        import_window.transient(self.master)  # 设置为父窗口的临时窗口
        import_window.grab_set()  # 保持窗口在顶层
        
        # 主容器
        main_frame = ctk.CTkFrame(import_window)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        
        # 滚动容器
        scroll_frame = ctk.CTkScrollableFrame(main_frame)
        scroll_frame.pack(fill="both", expand=True, padx=5, pady=5)
        
        # 获取角色库路径
        role_lib_path = os.path.join(self.filepath_var.get().strip(), "角色库")
        self.selected_roles = []  # 存储选中的角色名称
        
        # 动态加载角色分类
        if os.path.exists(role_lib_path):
            # 配置网格布局参数
            scroll_frame.columnconfigure(0, weight=1)
            max_roles_per_row = 4
            current_row = 0
            
            for category in os.listdir(role_lib_path):
                category_path = os.path.join(role_lib_path, category)
                if os.path.isdir(category_path):
                    # 创建分类容器
                    category_frame = ctk.CTkFrame(scroll_frame)
                    category_frame.grid(row=current_row, column=0, sticky="w", pady=(10,5), padx=5)
                    
                    # 添加分类标签
                    category_label = ctk.CTkLabel(category_frame, text=f"【{category}】", 
                                                font=("Microsoft YaHei", 12, "bold"))
                    category_label.grid(row=0, column=0, padx=(0,10), sticky="w")
                    
                    # 初始化角色排列参数
                    role_count = 0
                    row_num = 0
                    col_num = 1  # 从第1列开始（第0列是分类标签）
                    
                    # 添加角色复选框
                    for role_file in os.listdir(category_path):
                        if role_file.endswith(".txt"):
                            role_name = os.path.splitext(role_file)[0]
                            if not any(name == role_name for _, name in self.selected_roles):
                                chk = ctk.CTkCheckBox(category_frame, text=role_name)
                                chk.grid(row=row_num, column=col_num, padx=5, pady=2, sticky="w")
                                self.selected_roles.append((chk, role_name))
                                
                                # 更新行列位置
                                role_count += 1
                                col_num += 1
                                if col_num > max_roles_per_row:
                                    col_num = 1
                                    row_num += 1
                    
                    # 如果没有角色，调整分类标签占满整行
                    if role_count == 0:
                        category_label.grid(columnspan=max_roles_per_row+1, sticky="w")
                    
                    # 更新主布局的行号
                    current_row += 1
                    
                    # 添加分隔线
                    separator = ctk.CTkFrame(scroll_frame, height=1, fg_color="gray")
                    separator.grid(row=current_row, column=0, sticky="ew", pady=5)
                    current_row += 1
        
        # 底部按钮框架
        btn_frame = ctk.CTkFrame(main_frame)
        btn_frame.pack(fill="x", pady=10)
        
        # 选择按钮
        def confirm_selection():
            selected = [name for chk, name in self.selected_roles if chk.get() == 1]
            self.char_inv_text.delete("0.0", "end")
            self.char_inv_text.insert("0.0", ", ".join(selected))
            import_window.destroy()
            
        btn_confirm = ctk.CTkButton(btn_frame, text="选择", command=confirm_selection)
        btn_confirm.pack(side="left", padx=20)
        
        # 取消按钮
        btn_cancel = ctk.CTkButton(btn_frame, text="取消", command=import_window.destroy)
        btn_cancel.pack(side="right", padx=20)

    def show_role_library(self):
        save_path = self.filepath_var.get().strip()
        if not save_path:
            messagebox.showwarning("警告", "请先设置保存路径")
            return
        
        # 初始化LLM适配器
        llm_adapter = create_llm_adapter(
            interface_format=self.interface_format_var.get(),
            base_url=self.base_url_var.get(),
            model_name=self.model_name_var.get(),
            api_key=self.api_key_var.get(),
            temperature=self.temperature_var.get(),
            max_tokens=self.max_tokens_var.get(),
            timeout=self.timeout_var.get()
        )
        
        # 传递LLM适配器实例到角色库
        if hasattr(self, '_role_lib'):
            if self._role_lib.window and self._role_lib.window.winfo_exists():
                self._role_lib.window.destroy()
        
        self._role_lib = RoleLibrary(self.master, save_path, llm_adapter)  # 新增参数

    # ----------------- 将导入的各模块函数直接赋给类方法 -----------------
    generate_novel_architecture_ui = generate_novel_architecture_ui
    generate_chapter_blueprint_ui = generate_chapter_blueprint_ui
    generate_chapter_draft_ui = generate_chapter_draft_ui
    finalize_chapter_ui = finalize_chapter_ui
    do_consistency_check = do_consistency_check
    do_smart_fix = do_smart_fix
    generate_batch_ui = generate_batch_ui
    import_knowledge_handler = import_knowledge_handler
    clear_vectorstore_handler = clear_vectorstore_handler
    show_plot_arcs_ui = show_plot_arcs_ui
    load_config_btn = load_config_btn
    save_config_btn = save_config_btn
    load_novel_architecture = load_novel_architecture
    save_novel_architecture = save_novel_architecture
    load_chapter_blueprint = load_chapter_blueprint
    save_chapter_blueprint = save_chapter_blueprint
    load_character_state = load_character_state
    save_character_state = save_character_state
    load_global_summary = load_global_summary
    save_global_summary = save_global_summary
    refresh_chapters_list = refresh_chapters_list
    on_chapter_selected = on_chapter_selected
    save_current_chapter = save_current_chapter
    prev_chapter = prev_chapter
    next_chapter = next_chapter
    test_llm_config = test_llm_config
    test_embedding_config = test_embedding_config
    
    def browse_folder(self):
        selected_dir = filedialog.askdirectory()
        if selected_dir:
            self.filepath_var.set(selected_dir)
    
    def show_story_template_window(self):
        """显示故事走线模板选择窗口"""
        from ui.story_template_window import show_story_template_window
        current = self.story_template_var.get()
        result = show_story_template_window(self.master, current)
        if result is not None:
            self.story_template_var.set(result)
            if result:
                self.safe_log("✅ 已选择故事走线模板")
            else:
                self.safe_log("ℹ️ 已清空故事走线模板")
    
    def _update_topic_text(self, topic):
        """更新主题文本框内容"""
        try:
            self.topic_text.delete("0.0", "end")
            self.topic_text.insert("0.0", topic)
        except Exception as e:
            self.safe_log(f"❌ 更新主题失败: {str(e)}")