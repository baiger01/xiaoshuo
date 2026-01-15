# ui/story_template_window.py
# -*- coding: utf-8 -*-
"""
故事走线模板选择/管理弹窗
"""
import customtkinter as ctk
from tkinter import messagebox, simpledialog
from story_templates import (
    load_templates, save_templates, 
    get_all_categories, get_templates_by_category, get_template_content,
    add_template, delete_template, add_category
)


class StoryTemplateWindow(ctk.CTkToplevel):
    """故事走线模板选择窗口"""
    
    def __init__(self, parent, current_template=""):
        super().__init__(parent)
        self.title("故事走线模板")
        self.geometry("950x650")
        self.transient(parent)
        self.grab_set()
        
        self.result = None
        self.current_template = current_template
        self.selected_category = None
        self.selected_template_name = None
        
        self.setup_ui()
        self.center_window()
        self.refresh_template_list()
        
    def center_window(self):
        """居中显示窗口"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f"{width}x{height}+{x}+{y}")
        
    def setup_ui(self):
        """设置UI"""
        # 主容器
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(0, weight=1)
        
        # ========== 左侧：模板列表 ==========
        left_frame = ctk.CTkFrame(main_frame, width=280)
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10), pady=0)
        left_frame.grid_propagate(False)
        left_frame.rowconfigure(1, weight=1)
        left_frame.columnconfigure(0, weight=1)
        
        # 标题和添加按钮
        title_frame = ctk.CTkFrame(left_frame)
        title_frame.grid(row=0, column=0, sticky="ew", padx=5, pady=5)
        title_frame.columnconfigure(0, weight=1)
        
        ctk.CTkLabel(title_frame, text="模板列表", font=("Microsoft YaHei", 14, "bold")).grid(
            row=0, column=0, padx=5, pady=5, sticky="w"
        )
        
        # 添加分类按钮
        ctk.CTkButton(
            title_frame, text="+ 分类", width=60,
            command=self.add_new_category,
            font=("Microsoft YaHei", 11),
            fg_color="#4169E1"
        ).grid(row=0, column=1, padx=2, pady=5)
        
        # 添加模板按钮
        ctk.CTkButton(
            title_frame, text="+ 模板", width=60,
            command=self.add_new_template,
            font=("Microsoft YaHei", 11),
            fg_color="#2E8B57"
        ).grid(row=0, column=2, padx=2, pady=5)
        
        # 模板列表（使用ScrollableFrame）
        self.template_list_frame = ctk.CTkScrollableFrame(left_frame)
        self.template_list_frame.grid(row=1, column=0, sticky="nsew", padx=5, pady=5)
        
        # ========== 右侧：模板内容预览 ==========
        right_frame = ctk.CTkFrame(main_frame)
        right_frame.grid(row=0, column=1, sticky="nsew", pady=0)
        right_frame.columnconfigure(0, weight=1)
        right_frame.rowconfigure(1, weight=1)
        
        # 标题
        self.preview_title = ctk.CTkLabel(
            right_frame, text="选择一个模板查看内容", 
            font=("Microsoft YaHei", 14, "bold")
        )
        self.preview_title.grid(row=0, column=0, padx=10, pady=(10, 5), sticky="w")
        
        # 模板内容预览（只读）
        self.content_text = ctk.CTkTextbox(right_frame, font=("Microsoft YaHei", 12), wrap="word")
        self.content_text.grid(row=1, column=0, sticky="nsew", padx=10, pady=5)
        
        # 操作按钮
        action_frame = ctk.CTkFrame(right_frame)
        action_frame.grid(row=2, column=0, sticky="ew", padx=10, pady=5)
        action_frame.columnconfigure((0, 1), weight=1)
        
        ctk.CTkButton(
            action_frame, text="删除此模板", width=100,
            command=self.delete_selected_template,
            font=("Microsoft YaHei", 12),
            fg_color="#DC143C"
        ).grid(row=0, column=0, padx=5, pady=5, sticky="w")
        
        ctk.CTkButton(
            action_frame, text="编辑此模板", width=100,
            command=self.edit_selected_template,
            font=("Microsoft YaHei", 12),
            fg_color="#FF8C00"
        ).grid(row=0, column=1, padx=5, pady=5, sticky="w")
        
        # ========== 底部按钮 ==========
        btn_frame = ctk.CTkFrame(main_frame)
        btn_frame.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(10, 0))
        btn_frame.columnconfigure((0, 1, 2), weight=1)
        
        ctk.CTkButton(
            btn_frame, text="不使用模板", width=120,
            command=self.use_none,
            font=("Microsoft YaHei", 12),
            fg_color="gray"
        ).grid(row=0, column=0, padx=5, pady=5)
        
        ctk.CTkButton(
            btn_frame, text="取消", width=120,
            command=self.cancel,
            font=("Microsoft YaHei", 12),
            fg_color="gray"
        ).grid(row=0, column=1, padx=5, pady=5)
        
        ctk.CTkButton(
            btn_frame, text="使用选中模板", width=120,
            command=self.confirm,
            font=("Microsoft YaHei", 12),
            fg_color="#2E8B57"
        ).grid(row=0, column=2, padx=5, pady=5)
        
    def refresh_template_list(self):
        """刷新模板列表"""
        # 清空现有内容
        for widget in self.template_list_frame.winfo_children():
            widget.destroy()
            
        categories = get_all_categories()
        
        for category in categories:
            # 分类标题
            cat_label = ctk.CTkLabel(
                self.template_list_frame, 
                text=f"▼ {category}",
                font=("Microsoft YaHei", 12, "bold"),
                anchor="w"
            )
            cat_label.pack(fill="x", padx=5, pady=(10, 2))
            
            # 该分类下的模板
            templates = get_templates_by_category(category)
            for template_name in templates.keys():
                btn = ctk.CTkButton(
                    self.template_list_frame,
                    text=f"  {template_name}",
                    font=("Microsoft YaHei", 11),
                    anchor="w",
                    fg_color="transparent",
                    text_color=("gray10", "gray90"),
                    hover_color=("gray70", "gray30"),
                    command=lambda c=category, t=template_name: self.select_template(c, t)
                )
                btn.pack(fill="x", padx=10, pady=1)
                
    def select_template(self, category, template_name):
        """选择模板"""
        self.selected_category = category
        self.selected_template_name = template_name
        content = get_template_content(category, template_name)
        
        self.preview_title.configure(text=f"【{category}】{template_name}")
        self.content_text.configure(state="normal")
        self.content_text.delete("0.0", "end")
        self.content_text.insert("0.0", content)
        self.content_text.configure(state="disabled")
        
    def add_new_category(self):
        """添加新分类"""
        name = simpledialog.askstring("添加分类", "请输入分类名称：", parent=self)
        if name and name.strip():
            if add_category(name.strip()):
                self.refresh_template_list()
                messagebox.showinfo("成功", f"分类 '{name}' 已添加")
            else:
                messagebox.showwarning("提示", "该分类已存在")
                
    def add_new_template(self):
        """添加新模板"""
        # 弹出添加模板窗口
        AddTemplateDialog(self, self.on_template_added)
        
    def on_template_added(self):
        """模板添加后的回调"""
        self.refresh_template_list()
        
    def delete_selected_template(self):
        """删除选中的模板"""
        if not self.selected_category or not self.selected_template_name:
            messagebox.showwarning("提示", "请先选择一个模板")
            return
            
        if messagebox.askyesno("确认删除", f"确定要删除模板 '{self.selected_template_name}' 吗？"):
            if delete_template(self.selected_category, self.selected_template_name):
                self.selected_category = None
                self.selected_template_name = None
                self.preview_title.configure(text="选择一个模板查看内容")
                self.content_text.configure(state="normal")
                self.content_text.delete("0.0", "end")
                self.content_text.configure(state="disabled")
                self.refresh_template_list()
                messagebox.showinfo("成功", "模板已删除")
                
    def edit_selected_template(self):
        """编辑选中的模板"""
        if not self.selected_category or not self.selected_template_name:
            messagebox.showwarning("提示", "请先选择一个模板")
            return
            
        content = get_template_content(self.selected_category, self.selected_template_name)
        EditTemplateDialog(
            self, 
            self.selected_category, 
            self.selected_template_name, 
            content,
            self.on_template_edited
        )
        
    def on_template_edited(self):
        """模板编辑后的回调"""
        self.refresh_template_list()
        # 重新选择以刷新预览
        if self.selected_category and self.selected_template_name:
            self.select_template(self.selected_category, self.selected_template_name)
        
    def use_none(self):
        """不使用模板"""
        self.result = ""
        self.destroy()
        
    def cancel(self):
        """取消"""
        self.result = None
        self.destroy()
        
    def confirm(self):
        """确认使用选中模板"""
        if not self.selected_category or not self.selected_template_name:
            messagebox.showwarning("提示", "请先选择一个模板")
            return
            
        self.result = get_template_content(self.selected_category, self.selected_template_name)
        self.destroy()
        
    def get_result(self):
        """获取结果"""
        self.wait_window()
        return self.result


class AddTemplateDialog(ctk.CTkToplevel):
    """添加模板对话框"""
    
    def __init__(self, parent, callback):
        super().__init__(parent)
        self.title("添加新模板")
        self.geometry("600x500")
        self.transient(parent)
        self.grab_set()
        self.callback = callback
        
        self.setup_ui()
        self.center_window()
        
    def center_window(self):
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (300)
        y = (self.winfo_screenheight() // 2) - (250)
        self.geometry(f"600x500+{x}+{y}")
        
    def setup_ui(self):
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(3, weight=1)
        
        # 分类选择
        ctk.CTkLabel(main_frame, text="分类：", font=("Microsoft YaHei", 12)).grid(
            row=0, column=0, padx=5, pady=5, sticky="e"
        )
        categories = get_all_categories()
        self.category_var = ctk.StringVar(value=categories[0] if categories else "")
        self.category_combo = ctk.CTkComboBox(
            main_frame, values=categories, variable=self.category_var,
            font=("Microsoft YaHei", 12), width=200
        )
        self.category_combo.grid(row=0, column=1, padx=5, pady=5, sticky="w")
        
        # 模板名称
        ctk.CTkLabel(main_frame, text="模板名称：", font=("Microsoft YaHei", 12)).grid(
            row=1, column=0, padx=5, pady=5, sticky="e"
        )
        self.name_entry = ctk.CTkEntry(main_frame, font=("Microsoft YaHei", 12), width=300)
        self.name_entry.grid(row=1, column=1, padx=5, pady=5, sticky="w")
        
        # 模板内容
        ctk.CTkLabel(main_frame, text="模板内容：", font=("Microsoft YaHei", 12)).grid(
            row=2, column=0, padx=5, pady=5, sticky="ne"
        )
        self.content_text = ctk.CTkTextbox(main_frame, font=("Microsoft YaHei", 12), wrap="word")
        self.content_text.grid(row=2, column=1, rowspan=2, padx=5, pady=5, sticky="nsew")
        
        # 按钮
        btn_frame = ctk.CTkFrame(main_frame)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=10)
        
        ctk.CTkButton(btn_frame, text="取消", command=self.destroy, width=100).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="保存", command=self.save, width=100, fg_color="#2E8B57").pack(side="left", padx=10)
        
    def save(self):
        category = self.category_var.get().strip()
        name = self.name_entry.get().strip()
        content = self.content_text.get("0.0", "end").strip()
        
        if not category:
            messagebox.showwarning("提示", "请选择分类")
            return
        if not name:
            messagebox.showwarning("提示", "请输入模板名称")
            return
        if not content:
            messagebox.showwarning("提示", "请输入模板内容")
            return
            
        add_template(category, name, content)
        messagebox.showinfo("成功", f"模板 '{name}' 已保存")
        self.callback()
        self.destroy()


class EditTemplateDialog(ctk.CTkToplevel):
    """编辑模板对话框"""
    
    def __init__(self, parent, category, name, content, callback):
        super().__init__(parent)
        self.title(f"编辑模板 - {name}")
        self.geometry("600x500")
        self.transient(parent)
        self.grab_set()
        
        self.category = category
        self.name = name
        self.callback = callback
        
        self.setup_ui(content)
        self.center_window()
        
    def center_window(self):
        self.update_idletasks()
        x = (self.winfo_screenwidth() // 2) - (300)
        y = (self.winfo_screenheight() // 2) - (250)
        self.geometry(f"600x500+{x}+{y}")
        
    def setup_ui(self, content):
        main_frame = ctk.CTkFrame(self)
        main_frame.pack(fill="both", expand=True, padx=10, pady=10)
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # 标题
        ctk.CTkLabel(
            main_frame, 
            text=f"【{self.category}】{self.name}", 
            font=("Microsoft YaHei", 14, "bold")
        ).grid(row=0, column=0, padx=5, pady=10, sticky="w")
        
        # 内容编辑
        self.content_text = ctk.CTkTextbox(main_frame, font=("Microsoft YaHei", 12), wrap="word")
        self.content_text.grid(row=1, column=0, padx=5, pady=5, sticky="nsew")
        self.content_text.insert("0.0", content)
        
        # 按钮
        btn_frame = ctk.CTkFrame(main_frame)
        btn_frame.grid(row=2, column=0, pady=10)
        
        ctk.CTkButton(btn_frame, text="取消", command=self.destroy, width=100).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="保存", command=self.save, width=100, fg_color="#2E8B57").pack(side="left", padx=10)
        
    def save(self):
        content = self.content_text.get("0.0", "end").strip()
        if not content:
            messagebox.showwarning("提示", "模板内容不能为空")
            return
            
        add_template(self.category, self.name, content)
        messagebox.showinfo("成功", "模板已更新")
        self.callback()
        self.destroy()


def show_story_template_window(parent, current_template=""):
    """显示故事走线模板选择窗口，返回选择的模板内容"""
    window = StoryTemplateWindow(parent, current_template)
    return window.get_result()
