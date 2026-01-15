# ui/novel_list.py
# -*- coding: utf-8 -*-
"""
小说项目列表管理模块
支持创建、加载、删除多个小说项目
"""
import os
import json
import customtkinter as ctk
from tkinter import messagebox, filedialog
from datetime import datetime


class NovelListManager:
    """小说列表管理器"""
    
    def __init__(self, master, on_novel_selected_callback):
        """
        初始化小说列表管理器
        
        Args:
            master: 父窗口
            on_novel_selected_callback: 选择小说后的回调函数
        """
        self.master = master
        self.on_novel_selected = on_novel_selected_callback
        self.novels_root = "novels"  # 小说项目根目录
        self.current_novel = None
        
        # 确保小说根目录存在
        if not os.path.exists(self.novels_root):
            os.makedirs(self.novels_root)
    
    def get_novel_list(self):
        """获取所有小说项目列表"""
        novels = []
        
        if not os.path.exists(self.novels_root):
            return novels
        
        for name in os.listdir(self.novels_root):
            novel_path = os.path.join(self.novels_root, name)
            if os.path.isdir(novel_path):
                # 读取小说信息
                info_file = os.path.join(novel_path, "novel_info.json")
                if os.path.exists(info_file):
                    try:
                        with open(info_file, 'r', encoding='utf-8') as f:
                            info = json.load(f)
                            info['path'] = novel_path
                            info['folder_name'] = name
                            novels.append(info)
                    except:
                        # 如果读取失败，创建基本信息
                        novels.append({
                            'name': name,
                            'path': novel_path,
                            'folder_name': name,
                            'genre': '未知',
                            'chapters': self._count_chapters(novel_path),
                            'created_at': '未知',
                            'updated_at': '未知'
                        })
                else:
                    # 没有info文件，创建基本信息
                    novels.append({
                        'name': name,
                        'path': novel_path,
                        'folder_name': name,
                        'genre': '未知',
                        'chapters': self._count_chapters(novel_path),
                        'created_at': '未知',
                        'updated_at': '未知'
                    })
        
        # 按更新时间排序
        novels.sort(key=lambda x: x.get('updated_at', ''), reverse=True)
        return novels
    
    def _count_chapters(self, novel_path):
        """统计小说章节数"""
        chapters_dir = os.path.join(novel_path, "chapters")
        if not os.path.exists(chapters_dir):
            return 0
        
        count = 0
        for f in os.listdir(chapters_dir):
            if f.startswith("chapter_") and f.endswith(".txt"):
                count += 1
        return count
    
    def create_novel(self, name, genre, topic=""):
        """创建新小说项目"""
        # 清理名称中的非法字符
        safe_name = "".join(c for c in name if c.isalnum() or c in (' ', '_', '-', '（', '）', '(', ')'))
        safe_name = safe_name.strip()
        
        if not safe_name:
            return None, "小说名称不能为空"
        
        novel_path = os.path.join(self.novels_root, safe_name)
        
        if os.path.exists(novel_path):
            return None, f"小说 '{safe_name}' 已存在"
        
        try:
            # 创建目录结构
            os.makedirs(novel_path)
            os.makedirs(os.path.join(novel_path, "chapters"))
            
            # 创建小说信息文件
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            info = {
                'name': name,
                'genre': genre,
                'topic': topic,
                'chapters': 0,
                'created_at': now,
                'updated_at': now
            }
            
            with open(os.path.join(novel_path, "novel_info.json"), 'w', encoding='utf-8') as f:
                json.dump(info, f, ensure_ascii=False, indent=2)
            
            # 创建空的必要文件
            open(os.path.join(novel_path, "novel_architecture.txt"), 'w', encoding='utf-8').close()
            open(os.path.join(novel_path, "novel_directory.txt"), 'w', encoding='utf-8').close()
            open(os.path.join(novel_path, "character_state.txt"), 'w', encoding='utf-8').close()
            open(os.path.join(novel_path, "global_summary.txt"), 'w', encoding='utf-8').close()
            
            return novel_path, None
            
        except Exception as e:
            return None, f"创建失败: {str(e)}"
    
    def delete_novel(self, novel_path):
        """删除小说项目"""
        import shutil
        try:
            shutil.rmtree(novel_path)
            return True, None
        except Exception as e:
            return False, f"删除失败: {str(e)}"
    
    def update_novel_info(self, novel_path, **kwargs):
        """更新小说信息"""
        info_file = os.path.join(novel_path, "novel_info.json")
        
        try:
            if os.path.exists(info_file):
                with open(info_file, 'r', encoding='utf-8') as f:
                    info = json.load(f)
            else:
                info = {}
            
            info.update(kwargs)
            info['updated_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            info['chapters'] = self._count_chapters(novel_path)
            
            with open(info_file, 'w', encoding='utf-8') as f:
                json.dump(info, f, ensure_ascii=False, indent=2)
            
            return True
        except:
            return False


def show_novel_list_dialog(master, novel_manager, on_select_callback):
    """显示小说列表对话框"""
    dialog = ctk.CTkToplevel(master)
    dialog.title("📚 小说项目管理")
    dialog.geometry("700x500")
    dialog.transient(master)
    dialog.grab_set()
    
    # 主容器
    main_frame = ctk.CTkFrame(dialog)
    main_frame.pack(fill="both", expand=True, padx=10, pady=10)
    main_frame.columnconfigure(0, weight=1)
    main_frame.rowconfigure(1, weight=1)
    
    # 标题和新建按钮
    header_frame = ctk.CTkFrame(main_frame)
    header_frame.grid(row=0, column=0, sticky="ew", pady=(0, 10))
    header_frame.columnconfigure(0, weight=1)
    
    title_label = ctk.CTkLabel(
        header_frame,
        text="📚 我的小说项目",
        font=("Microsoft YaHei", 18, "bold")
    )
    title_label.grid(row=0, column=0, sticky="w", padx=10)
    
    def create_new_novel():
        show_create_novel_dialog(dialog, novel_manager, lambda: refresh_list())
    
    new_btn = ctk.CTkButton(
        header_frame,
        text="➕ 新建小说",
        command=create_new_novel,
        font=("Microsoft YaHei", 12),
        fg_color="#2E8B57",
        width=120
    )
    new_btn.grid(row=0, column=1, padx=10)
    
    # 小说列表
    list_frame = ctk.CTkScrollableFrame(main_frame)
    list_frame.grid(row=1, column=0, sticky="nsew")
    list_frame.columnconfigure(0, weight=1)
    
    novel_cards = []
    
    def refresh_list():
        # 清空现有列表
        for card in novel_cards:
            card.destroy()
        novel_cards.clear()
        
        novels = novel_manager.get_novel_list()
        
        if not novels:
            empty_label = ctk.CTkLabel(
                list_frame,
                text="暂无小说项目，点击上方「新建小说」开始创作",
                font=("Microsoft YaHei", 14),
                text_color="gray"
            )
            empty_label.grid(row=0, column=0, pady=50)
            novel_cards.append(empty_label)
            return
        
        for i, novel in enumerate(novels):
            card = create_novel_card(list_frame, novel, i, novel_manager, 
                                    on_select_callback, dialog, refresh_list)
            novel_cards.append(card)
    
    refresh_list()
    
    # 底部按钮
    bottom_frame = ctk.CTkFrame(main_frame)
    bottom_frame.grid(row=2, column=0, sticky="ew", pady=(10, 0))
    
    close_btn = ctk.CTkButton(
        bottom_frame,
        text="关闭",
        command=dialog.destroy,
        font=("Microsoft YaHei", 12),
        width=100
    )
    close_btn.pack(side="right", padx=10)


def create_novel_card(parent, novel, index, novel_manager, on_select, dialog, refresh_callback):
    """创建小说卡片"""
    card = ctk.CTkFrame(parent, corner_radius=10)
    card.grid(row=index, column=0, sticky="ew", pady=5, padx=5)
    card.columnconfigure(1, weight=1)
    
    # 小说图标
    icon_label = ctk.CTkLabel(
        card,
        text="📖",
        font=("Microsoft YaHei", 24)
    )
    icon_label.grid(row=0, column=0, rowspan=2, padx=10, pady=10)
    
    # 小说名称
    name_label = ctk.CTkLabel(
        card,
        text=novel.get('name', '未命名'),
        font=("Microsoft YaHei", 14, "bold"),
        anchor="w"
    )
    name_label.grid(row=0, column=1, sticky="w", padx=5, pady=(10, 0))
    
    # 小说信息
    info_text = f"类型: {novel.get('genre', '未知')} | 章节: {novel.get('chapters', 0)}章 | 更新: {novel.get('updated_at', '未知')}"
    info_label = ctk.CTkLabel(
        card,
        text=info_text,
        font=("Microsoft YaHei", 11),
        text_color="gray",
        anchor="w"
    )
    info_label.grid(row=1, column=1, sticky="w", padx=5, pady=(0, 10))
    
    # 按钮区域
    btn_frame = ctk.CTkFrame(card, fg_color="transparent")
    btn_frame.grid(row=0, column=2, rowspan=2, padx=10, pady=10)
    
    # 打开按钮
    def open_novel():
        on_select(novel['path'], novel)
        dialog.destroy()
    
    open_btn = ctk.CTkButton(
        btn_frame,
        text="打开",
        command=open_novel,
        font=("Microsoft YaHei", 11),
        fg_color="#1E90FF",
        width=60
    )
    open_btn.grid(row=0, column=0, padx=2)
    
    # 删除按钮
    def delete_novel():
        if messagebox.askyesno("确认删除", f"确定要删除小说「{novel.get('name', '')}」吗？\n此操作不可恢复！"):
            success, error = novel_manager.delete_novel(novel['path'])
            if success:
                messagebox.showinfo("成功", "小说已删除")
                refresh_callback()
            else:
                messagebox.showerror("错误", error)
    
    del_btn = ctk.CTkButton(
        btn_frame,
        text="删除",
        command=delete_novel,
        font=("Microsoft YaHei", 11),
        fg_color="#DC143C",
        width=60
    )
    del_btn.grid(row=0, column=1, padx=2)
    
    return card


def show_create_novel_dialog(parent, novel_manager, on_created_callback):
    """显示创建小说对话框"""
    dialog = ctk.CTkToplevel(parent)
    dialog.title("✨ 新建小说项目")
    dialog.geometry("500x400")
    dialog.transient(parent)
    dialog.grab_set()
    
    # 主容器
    main_frame = ctk.CTkFrame(dialog)
    main_frame.pack(fill="both", expand=True, padx=20, pady=20)
    main_frame.columnconfigure(1, weight=1)
    
    # 标题
    title_label = ctk.CTkLabel(
        main_frame,
        text="✨ 创建新小说",
        font=("Microsoft YaHei", 16, "bold")
    )
    title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
    
    # 小说名称
    name_label = ctk.CTkLabel(main_frame, text="小说名称:", font=("Microsoft YaHei", 12))
    name_label.grid(row=1, column=0, sticky="e", padx=10, pady=10)
    
    name_entry = ctk.CTkEntry(main_frame, font=("Microsoft YaHei", 12))
    name_entry.grid(row=1, column=1, sticky="ew", padx=10, pady=10)
    
    # 小说类型
    genre_label = ctk.CTkLabel(main_frame, text="小说类型:", font=("Microsoft YaHei", 12))
    genre_label.grid(row=2, column=0, sticky="e", padx=10, pady=10)
    
    genre_options = [
        "玄幻", "都市", "仙侠", "科幻", "历史", "军事", "悬疑", "言情",
        "武侠", "奇幻", "游戏", "竞技", "灵异", "二次元", "现实", "轻小说",
        "穿越重生", "末世", "系统流", "无限流"
    ]
    genre_var = ctk.StringVar(value="玄幻")
    genre_combo = ctk.CTkComboBox(
        main_frame, 
        values=genre_options,
        variable=genre_var,
        font=("Microsoft YaHei", 12)
    )
    genre_combo.grid(row=2, column=1, sticky="ew", padx=10, pady=10)
    
    # 小说简介
    topic_label = ctk.CTkLabel(main_frame, text="小说简介:", font=("Microsoft YaHei", 12))
    topic_label.grid(row=3, column=0, sticky="ne", padx=10, pady=10)
    
    topic_text = ctk.CTkTextbox(main_frame, height=100, font=("Microsoft YaHei", 12))
    topic_text.grid(row=3, column=1, sticky="ew", padx=10, pady=10)
    
    # 按钮区域
    btn_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
    btn_frame.grid(row=4, column=0, columnspan=2, pady=20)
    
    def create():
        name = name_entry.get().strip()
        genre = genre_var.get()
        topic = topic_text.get("0.0", "end").strip()
        
        if not name:
            messagebox.showwarning("提示", "请输入小说名称")
            return
        
        path, error = novel_manager.create_novel(name, genre, topic)
        
        if error:
            messagebox.showerror("错误", error)
        else:
            messagebox.showinfo("成功", f"小说「{name}」创建成功！")
            dialog.destroy()
            on_created_callback()
    
    create_btn = ctk.CTkButton(
        btn_frame,
        text="✅ 创建",
        command=create,
        font=("Microsoft YaHei", 12),
        fg_color="#2E8B57",
        width=100
    )
    create_btn.pack(side="left", padx=10)
    
    cancel_btn = ctk.CTkButton(
        btn_frame,
        text="取消",
        command=dialog.destroy,
        font=("Microsoft YaHei", 12),
        width=100
    )
    cancel_btn.pack(side="left", padx=10)
