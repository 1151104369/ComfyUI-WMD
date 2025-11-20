#!/usr/bin/env python3
"""
ComfyUI 工作流模型下载器 - 增强版图形界面
支持设置下载目录和镜像站，显示下载速度和文件大小
"""

import json
import os
import requests
import threading
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from typing import List, Dict
import sys
import time
import webbrowser
import platform
import urllib.parse

class ComfyUIDownloaderGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("ComfyUI 工作流模型下载器")
        self.root.geometry("885x710")
        
<<<<<<< HEAD
        # 设置窗口图标
        self.set_window_icon()
        
=======
>>>>>>> 243eaa52a2752c94a13094706b1d7ec1b5515abf
        # 下载状态
        self.downloading = False
        self.fetching_sizes = False
        self.current_file = None
        self.start_time = None
        
        # 获取系统文档目录
        self.documents_dir = Path.home() / "Documents"
        
        # 工作流目录配置
        self.workflow_dirs = {
            "默认工作流": self.documents_dir / "ComfyUI" / "user" / "default" / "workflows",
            "模板工作流": self.documents_dir / "ComfyUI" / ".venv" / "Lib" / "site-packages" / "comfyui_workflow_templates" / "templates"
        }
        
        # 当前选择的工作流目录
        self.selected_workflow_dir = tk.StringVar(value="模板工作流")
        
        # 存储模型大小信息
        self.model_sizes = {}
        
        # 存储模型状态信息
        self.model_status = {}
        
        # 创建界面
        self.create_widgets()
    
    def create_widgets(self):
        # 主框架
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置行
        config_frame = ttk.LabelFrame(main_frame, text="下载配置", padding="10")
        config_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # 工作流目录选择
        ttk.Label(config_frame, text="工作流目录:").grid(row=0, column=0, sticky=tk.W, pady=5)
        
        # 单选框选择工作流目录
        radio_frame = ttk.Frame(config_frame)
        radio_frame.grid(row=0, column=1, columnspan=2, sticky=(tk.W, tk.E), padx=5, pady=5)
        
        for i, (name, path) in enumerate(self.workflow_dirs.items()):
            # 检查目录是否存在
            exists = path.exists()
            display_name = f"{name} {'(不存在)' if not exists else ''}"
            
            rb = ttk.Radiobutton(
                radio_frame, 
                text=display_name, 
                variable=self.selected_workflow_dir, 
                value=name,
                state="normal" if exists else "disabled"
            )
            rb.grid(row=0, column=i, sticky=tk.W, padx=(0, 20))
        
        # 工作流文件选择
        ttk.Label(config_frame, text="工作流文件:").grid(row=1, column=0, sticky=tk.W, pady=5)
        self.workflow_var = tk.StringVar()
        self.workflow_entry = ttk.Entry(config_frame, textvariable=self.workflow_var, width=50)
        self.workflow_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), padx=5, pady=5)
        
        # 工作流文件浏览按钮
        workflow_button_frame = ttk.Frame(config_frame)
        workflow_button_frame.grid(row=1, column=2, padx=5, pady=5)
        ttk.Button(workflow_button_frame, text="浏览", command=self.browse_workflow).pack(side=tk.LEFT, padx=2)
        ttk.Button(workflow_button_frame, text="打开目录", command=self.open_workflow_dir).pack(side=tk.LEFT, padx=2)
        
        # 下载目录选择
        ttk.Label(config_frame, text="模型目录:").grid(row=2, column=0, sticky=tk.W, pady=5)
        # 使用绝对路径，避免在运行目录下创建
        self.download_dir_var = tk.StringVar(value="F:/LLM/ComfyUI/models")
        download_dir_entry = ttk.Entry(config_frame, textvariable=self.download_dir_var, width=50)
        download_dir_entry.grid(row=2, column=1, sticky=(tk.W, tk.E), padx=5, pady=5)
        
        # 模型目录浏览按钮
        model_button_frame = ttk.Frame(config_frame)
        model_button_frame.grid(row=2, column=2, padx=5, pady=5)
        ttk.Button(model_button_frame, text="浏览", command=self.browse_download_dir).pack(side=tk.LEFT, padx=2)
        ttk.Button(model_button_frame, text="打开目录", command=self.open_model_dir).pack(side=tk.LEFT, padx=2)
        
        # 镜像站设置
        mirror_frame = ttk.Frame(config_frame)
        mirror_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=5)
        
        ttk.Label(mirror_frame, text="下载源:").grid(row=0, column=0, sticky=tk.W)
        self.mirror_source = tk.StringVar(value="hf_mirror")
        ttk.Radiobutton(mirror_frame, text="Hugging Face 镜像站", 
                       variable=self.mirror_source, value="hf_mirror").grid(row=0, column=1, sticky=tk.W, padx=(10, 20))
        ttk.Radiobutton(mirror_frame, text="魔塔社区 (ModelScope)", 
                       variable=self.mirror_source, value="modelscope").grid(row=0, column=2, sticky=tk.W)
        
        # 按钮框架
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=1, column=0, columnspan=2, pady=10)
        
        ttk.Button(button_frame, text="解析工作流", command=self.parse_workflow).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="开始下载", command=self.start_download).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="停止下载", command=self.stop_download).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="清空列表", command=self.clear_list).pack(side=tk.LEFT, padx=5)
        
        # 模型列表
        list_frame = ttk.LabelFrame(main_frame, text="模型列表 (双击打开所在目录)", padding="10")
        list_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        # 创建树形视图显示模型
        columns = ("名称", "目录", "大小", "状态", "URL")
        self.tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)
        
        # 设置列标题
        for col in columns:
            self.tree.heading(col, text=col)
        
        # 设置列宽度
        self.tree.column("名称", width=200)
        self.tree.column("目录", width=100)
        self.tree.column("大小", width=100)
        self.tree.column("状态", width=120)
        self.tree.column("URL", width=300)
        
        # 绑定双击事件
        self.tree.bind("<Double-1>", self.on_tree_double_click)
        
        # 添加滚动条
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # 状态信息和进度条区域 - 紧密排列
        status_frame = ttk.Frame(main_frame)
        status_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=2)
        status_frame.columnconfigure(0, weight=1)
        
        # 使用pack布局管理器来确保紧密排列
        # 状态信息显示在进度条上方 - 单行显示
        status_info_frame = ttk.Frame(status_frame)
        status_info_frame.pack(fill=tk.X, pady=0)
        status_info_frame.columnconfigure(0, weight=1)
        status_info_frame.columnconfigure(1, weight=1)
        status_info_frame.columnconfigure(2, weight=1)
        
        self.status_var = tk.StringVar(value="就绪")
        status_label = ttk.Label(status_info_frame, textvariable=self.status_var, anchor=tk.W)
        status_label.grid(row=0, column=0, sticky=tk.W, padx=(0, 10))
        
        self.file_size_var = tk.StringVar(value="")
        size_label = ttk.Label(status_info_frame, textvariable=self.file_size_var, anchor=tk.W)
        size_label.grid(row=0, column=1, sticky=tk.W, padx=(0, 10))
        
        self.speed_var = tk.StringVar(value="")
        speed_label = ttk.Label(status_info_frame, textvariable=self.speed_var, anchor=tk.W)
        speed_label.grid(row=0, column=2, sticky=tk.W)
        
        # 整体进度条
        overall_frame = ttk.Frame(status_frame)
        overall_frame.pack(fill=tk.X, pady=(2, 0))
        overall_frame.columnconfigure(1, weight=1)
        
        ttk.Label(overall_frame, text="整体进度:", width=8).grid(row=0, column=0, sticky=tk.W)
        self.progress_var = tk.DoubleVar()
        # 不使用固定长度的进度条，让它根据容器大小自动调整
        self.progress_bar = ttk.Progressbar(overall_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(5, 0))
        
        # 当前文件进度条
        file_frame = ttk.Frame(status_frame)
        file_frame.pack(fill=tk.X, pady=(3, 0))
        file_frame.columnconfigure(1, weight=1)
        
        ttk.Label(file_frame, text="当前文件:", width=8).grid(row=0, column=0, sticky=tk.W)
        self.file_progress_var = tk.DoubleVar()
        # 不使用固定长度的进度条，让它根据容器大小自动调整
        self.file_progress_bar = ttk.Progressbar(file_frame, variable=self.file_progress_var, maximum=100)
        self.file_progress_bar.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(5, 0))
        
        # 配置网格权重
        main_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(2, weight=1)
        list_frame.columnconfigure(0, weight=1)
        list_frame.rowconfigure(0, weight=1)
        config_frame.columnconfigure(1, weight=1)
        
        # 存储模型数据
        self.models = []
    
<<<<<<< HEAD
    def set_window_icon(self):
        """设置窗口图标"""
        try:
            # 尝试加载图标文件
            icon_path = Path(__file__).parent / "app_icon.ico"
            
            # 检查是否在打包环境中
            if getattr(sys, 'frozen', False):
                # 打包后的exe环境
                icon_path = Path(sys._MEIPASS) / "app_icon.ico"
            
            # 检查图标文件是否存在
            if icon_path.exists():
                self.root.iconbitmap(str(icon_path))
            else:
                print(f"图标文件不存在: {icon_path}")
        except Exception as e:
            # 如果设置图标失败，不报错，继续运行
            print(f"设置窗口图标失败: {e}")
            pass
    
=======
>>>>>>> 243eaa52a2752c94a13094706b1d7ec1b5515abf
    def get_selected_workflow_path(self):
        """获取选中的工作流目录路径"""
        selected = self.selected_workflow_dir.get()
        return self.workflow_dirs.get(selected, self.workflow_dirs["默认工作流"])
    
    def browse_workflow(self):
        """浏览工作流文件"""
        # 获取选中的工作流目录
        selected_dir = self.get_selected_workflow_path()
        
        # 检查目录是否存在
        if not selected_dir.exists():
            messagebox.showwarning("警告", f"选中的工作流目录不存在:\n{selected_dir}")
            return
        
        filename = filedialog.askopenfilename(
            title="选择工作流文件",
            initialdir=selected_dir,
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        if filename:
            self.workflow_var.set(filename)
            self.parse_workflow()
    
    def browse_download_dir(self):
        """浏览下载目录"""
        directory = filedialog.askdirectory(
            title="选择模型下载目录",
            initialdir=self.download_dir_var.get()
        )
        if directory:
            self.download_dir_var.set(directory)
    
    def open_workflow_dir(self):
        """打开工作流目录"""
        # 获取选中的工作流目录
        selected_dir = self.get_selected_workflow_path()
        
        if selected_dir.exists():
            self.open_directory(selected_dir)
        else:
            messagebox.showwarning("警告", f"工作流目录不存在:\n{selected_dir}")
    
    def open_model_dir(self):
        """打开模型目录"""
        model_dir = self.download_dir_var.get()
        if os.path.exists(model_dir):
            self.open_directory(model_dir)
        else:
            messagebox.showwarning("警告", f"模型目录不存在: {model_dir}")
    
    def on_tree_double_click(self, event):
        """处理树形视图双击事件"""
        item = self.tree.selection()[0] if self.tree.selection() else None
        if item:
            values = self.tree.item(item, "values")
            if values:
                model_name = values[0]
                directory = values[1]  # 模型目录（如 loras, checkpoints 等）
                
                # 查找对应的模型信息
                model_info = None
                for model in self.models:
                    if model["name"] == model_name:
                        model_info = model
                        break
                
                if model_info:
                    # 打开模型所在目录
                    target_dir = Path(self.download_dir_var.get()) / model_info["directory"]
                    if target_dir.exists():
                        self.open_directory(target_dir)
                    else:
                        messagebox.showinfo("提示", f"模型目录不存在:\n{target_dir}")
    
    def open_directory(self, path):
        """打开目录"""
        try:
            if platform.system() == "Windows":
                os.startfile(str(path))
            elif platform.system() == "Darwin":  # macOS
                os.system(f'open "{path}"')
            else:  # Linux
                os.system(f'xdg-open "{path}"')
        except Exception as e:
            messagebox.showerror("错误", f"无法打开目录: {str(e)}")
    
    def convert_url_to_mirror(self, url):
        """根据选择的镜像站转换URL"""
        if self.mirror_source.get() == "hf_mirror":
            # 使用 Hugging Face 镜像站
            return url.replace("https://huggingface.co", "https://hf-mirror.com")
        elif self.mirror_source.get() == "modelscope":
            # 使用魔塔社区 (ModelScope)
            # 将 Hugging Face URL 转换为 ModelScope URL
            if "huggingface.co" in url:
                # 提取仓库和文件路径信息
                parsed_url = urllib.parse.urlparse(url)
                path_parts = parsed_url.path.split('/')
                
                # 查找 'resolve' 在路径中的位置
                try:
                    resolve_index = path_parts.index('resolve')
                    repo_parts = path_parts[1:resolve_index]  # 仓库部分
                    file_path = '/'.join(path_parts[resolve_index+2:])  # 文件路径部分
                    
                    # 构建 ModelScope URL
                    repo_name = '/'.join(repo_parts)
                    modelscope_url = f"https://modelscope.cn/api/v1/models/{repo_name}/repo?Revision=master&FilePath={file_path}"
                    return modelscope_url
                except ValueError:
                    # 如果无法解析URL格式，返回原URL
                    return url
            else:
                # 如果不是Hugging Face URL，返回原URL
                return url
        else:
            # 默认返回原URL
            return url
    
    def parse_workflow(self):
        """解析工作流文件并自动获取文件大小"""
        workflow_file = self.workflow_var.get()
        if not workflow_file or not os.path.exists(workflow_file):
            messagebox.showerror("错误", "请选择有效的工作流文件")
            return
        
        try:
            with open(workflow_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            self.models = []
            self.model_sizes = {}  # 清空模型大小信息
            self.model_status = {}  # 清空模型状态信息
            
            # 遍历 definitions -> subgraphs -> nodes
            definitions = data.get("definitions", {})
            subgraphs = definitions.get("subgraphs", [])
            
            for subgraph in subgraphs:
                nodes = subgraph.get("nodes", [])
                for node in nodes:
                    properties = node.get("properties", {})
                    if "models" in properties:
                        model_list = properties["models"]
                        if isinstance(model_list, list):
                            for model_info in model_list:
                                if all(key in model_info for key in ["name", "url", "directory"]):
                                    self.models.append(model_info)
                                    # 初始化模型大小为未知
                                    self.model_sizes[model_info["name"]] = "获取中..."
                                    # 初始化模型状态为检查中
                                    self.model_status[model_info["name"]] = "检查中..."
                                    
            # 遍历 根节点下的 nodes
            nodes = data.get("nodes", [])
            for node in nodes:
                properties = node.get("properties", {})
                if "models" in properties:
                    model_list = properties["models"]
                    if isinstance(model_list, list):
                        for model_info in model_list:
                            if all(key in model_info for key in ["name", "url", "directory"]):
                                self.models.append(model_info)
                                # 初始化模型大小为未知
                                self.model_sizes[model_info["name"]] = "获取中..."
                                # 初始化模型状态为检查中
                                self.model_status[model_info["name"]] = "检查中..."
            
            # 更新模型列表显示
            self.update_model_list()
            
            if not self.models:
                messagebox.showinfo("提示", "工作流中没有找到模型信息")
                return
                
            self.status_var.set(f"找到 {len(self.models)} 个模型，正在检查文件状态...")
            
            # 自动开始获取文件大小和检查文件状态
            self.fetching_sizes = True
            thread = threading.Thread(target=self.fetch_all_file_sizes_and_status)
            thread.daemon = True
            thread.start()
                
        except Exception as e:
            messagebox.showerror("错误", f"解析工作流文件时出错:\n{str(e)}")
    
    def fetch_all_file_sizes_and_status(self):
        """获取所有模型文件的大小和状态"""
        total = len(self.models)
        success_count = 0
        
        for i, model in enumerate(self.models):
            if not self.fetching_sizes:  # 如果用户停止了获取，退出循环
                break
                
            # 更新状态和进度
            self.status_var.set(f"检查文件状态 ({i+1}/{total}): {model['name']}")
            self.progress_var.set((i / total) * 100)
            
            # 获取文件大小和状态
            try:
                size, status = self.get_file_size_and_status(model)
                if size:
                    success_count += 1
                    self.model_sizes[model["name"]] = size
                    self.model_status[model["name"]] = status
                    self.update_model_size_and_status(model["name"], size, status)
            except Exception as e:
                print(f"获取文件大小和状态失败 {model['name']}: {str(e)}")
                self.model_sizes[model["name"]] = "获取失败"
                self.model_status[model["name"]] = "检查失败"
                self.update_model_size_and_status(model["name"], "获取失败", "检查失败")
            
            # 更新进度
            self.progress_var.set(((i + 1) / total) * 100)
        
        self.fetching_sizes = False
        self.status_var.set(f"文件检查完成: {success_count}/{total} 成功")
        self.progress_var.set(0)
    
    def get_file_size_and_status(self, model_info):
        """获取单个文件的大小和状态"""
        url = model_info["url"]
        name = model_info["name"]
        directory = model_info["directory"]
        
        # 根据选择的镜像站转换URL
        url = self.convert_url_to_mirror(url)
        
        # 检查本地是否已存在
        target_dir = Path(self.download_dir_var.get()) / directory
        file_path = target_dir / name
        
        if file_path.exists():
            # 文件已存在，获取本地文件大小
            local_size = file_path.stat().st_size
            local_size_str = self.format_file_size(local_size)
            
            # 尝试获取远程文件大小进行比较
            remote_size = self.get_remote_file_size(url, name)
            
            if remote_size and remote_size != "获取失败" and remote_size != "大小未知":
                # 比较本地和远程文件大小
                remote_size_bytes = self.parse_file_size(remote_size)
                # 使用更宽松的比较，允许有小的差异（比如1%的差异）
                if remote_size_bytes > 0 and abs(local_size - remote_size_bytes) / remote_size_bytes < 0.01:
                    return local_size_str, "已存在(完整)"
                else:
                    return local_size_str, "已存在(大小不匹配)"
            else:
                # 如果无法获取远程文件大小，假设本地文件是完整的
                return local_size_str, "已存在(已验证)"
        
        # 文件不存在，获取远程文件大小
        remote_size = self.get_remote_file_size(url, name)
        if remote_size and remote_size != "获取失败" and remote_size != "大小未知":
            return remote_size, "等待下载"
        else:
            return "未知", "等待下载(大小未知)"
    
    def get_remote_file_size(self, url, name):
        """获取远程文件大小"""
        try:
            session = requests.Session()
            
            # 对于 ModelScope，需要特殊处理
            if "modelscope.cn" in url:
                # ModelScope 可能需要处理重定向
                response = session.get(url, allow_redirects=True, stream=True, timeout=10)
            else:
                response = session.head(url, allow_redirects=True, timeout=10)
            
            response.raise_for_status()
            
            # 从响应头获取文件大小
            content_length = response.headers.get('content-length')
            if content_length:
                file_size = int(content_length)
                return self.format_file_size(file_size)
            else:
                # 如果HEAD请求没有返回文件大小，尝试使用GET请求（只获取头部）
                if "modelscope.cn" not in url:  # ModelScope 已经使用了GET
                    response = session.get(url, stream=True, timeout=10)
                    response.raise_for_status()
                
                content_length = response.headers.get('content-length')
                if content_length:
                    file_size = int(content_length)
                    return self.format_file_size(file_size)
                else:
                    return "大小未知"
                
        except Exception as e:
            print(f"获取文件大小失败 {name}: {str(e)}")
            return "获取失败"
    
    def parse_file_size(self, size_str):
        """将格式化的文件大小字符串解析为字节数"""
        if size_str == "获取失败" or size_str == "大小未知" or size_str == "未知":
            return 0
        
        # 处理带空格的文件大小字符串（如 "6.27 GB"）
        try:
            # 分割数字和单位
            parts = size_str.strip().split()
            if len(parts) == 2:
                number_str, unit = parts
            elif len(parts) == 1:
                # 如果没有空格，尝试从字符串末尾提取单位
                number_str = ""
                unit = ""
                for i, char in enumerate(size_str):
                    if char.isdigit() or char == '.':
                        number_str += char
                    else:
                        unit = size_str[i:].strip()
                        break
            else:
                return 0
            
            # 转换为数字
            number = float(number_str)
            
            # 根据单位计算字节数
            units = {"B": 1, "KB": 1024, "MB": 1024**2, "GB": 1024**3, "TB": 1024**4}
            
            # 查找匹配的单位（不区分大小写）
            for unit_name, multiplier in units.items():
                if unit.upper().startswith(unit_name.upper()):
                    return int(number * multiplier)
            
            # 如果没有找到匹配的单位，尝试直接解析
            if unit.upper() in ["B", "BYTE", "BYTES"]:
                return int(number)
            elif unit.upper() in ["K", "KB", "KILOBYTE", "KILOBYTES"]:
                return int(number * 1024)
            elif unit.upper() in ["M", "MB", "MEGABYTE", "MEGABYTES"]:
                return int(number * 1024**2)
            elif unit.upper() in ["G", "GB", "GIGABYTE", "GIGABYTES"]:
                return int(number * 1024**3)
            elif unit.upper() in ["T", "TB", "TERABYTE", "TERABYTES"]:
                return int(number * 1024**4)
            
            return 0
        except Exception as e:
            print(f"解析文件大小失败 '{size_str}': {str(e)}")
            return 0
    
    def update_model_list(self):
        """更新模型列表显示"""
        # 清空现有列表
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # 添加模型到列表
        for model in self.models:
            size = self.model_sizes.get(model["name"], "获取中...")
            status = self.model_status.get(model["name"], "检查中...")
            self.tree.insert("", "end", values=(
                model["name"],
                model["directory"],
                size,
                status,
                model["url"]
            ))
    
    def update_model_size_and_status(self, model_name, size, status):
        """更新单个模型的大小和状态显示"""
        # 使用after方法确保在主线程中更新UI
        self.root.after(0, self._update_model_size_and_status, model_name, size, status)
    
    def _update_model_size_and_status(self, model_name, size, status):
        """在主线程中更新模型大小和状态"""
        for item in self.tree.get_children():
            values = self.tree.item(item, "values")
            if values and values[0] == model_name:
                # 更新文件大小和状态
                new_values = (values[0], values[1], size, status, values[4])
                self.tree.item(item, values=new_values)
                break
        # 强制刷新UI
        self.tree.update()
    
    def clear_list(self):
        """清空模型列表"""
        self.models = []
        self.model_sizes = {}
        self.model_status = {}
        self.update_model_list()
        self.status_var.set("列表已清空")
        self.progress_var.set(0)
        self.file_progress_var.set(0)
        self.file_size_var.set("")
        self.speed_var.set("")
    
    def start_download(self):
        """开始下载"""
        if not self.models:
            messagebox.showwarning("警告", "没有可下载的模型")
            return
        
        if self.downloading:
            messagebox.showwarning("警告", "下载正在进行中")
            return
        
        # 创建下载目录
        download_dir = Path(self.download_dir_var.get())
        try:
            download_dir.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            messagebox.showerror("错误", f"无法创建下载目录:\n{str(e)}")
            return
        
        # 在新线程中开始下载
        self.downloading = True
        thread = threading.Thread(target=self.download_all_models)
        thread.daemon = True
        thread.start()
    
    def stop_download(self):
        """停止下载"""
        if self.downloading:
            self.downloading = False
            self.status_var.set("下载已停止")
        if self.fetching_sizes:
            self.fetching_sizes = False
            self.status_var.set("文件检查已停止")
    
    def download_all_models(self):
        """下载所有模型"""
        total = len(self.models)
        success_count = 0
        
        for i, model in enumerate(self.models):
            if not self.downloading:
                break
                
            self.current_file = model["name"]
            self.status_var.set(f"下载中 ({i+1}/{total}): {self.current_file}")
            self.progress_var.set((i / total) * 100)
            self.file_progress_var.set(0)
            self.file_size_var.set("")
            self.speed_var.set("")
            
            # 更新列表状态，这里更新后所有状态都被改了，所以这里不需要更新，改到单个下载时开始下载在更新
            # self.update_model_status(model["name"], "下载中...")

            # 下载模型
            if self.download_model(model):
                success_count += 1
                # 下载完成后，更新状态如果已存在的不处理，否则标记为下载完成
                current_status = self.model_status.get(model["name"], "")
                if not ("已存在" in current_status):# 已存在的不处理
                    self.update_model_status(model["name"], "已存在(已下载)")
            else:
                self.update_model_status(model["name"], "下载失败")
            
            # 更新进度
            self.progress_var.set(((i + 1) / total) * 100)
        
        self.downloading = False
        self.status_var.set(f"下载完成: {success_count}/{total} 成功")
        self.current_file = None
        self.file_progress_var.set(0)
        self.file_size_var.set("")
        self.speed_var.set("")
        
        # 显示完成消息
        if success_count == total:
            messagebox.showinfo("完成", f"所有 {total} 个模型下载完成")
        else:
            messagebox.showwarning("完成", f"下载完成: {success_count}/{total} 个模型成功")
    
    def download_model(self, model_info: Dict) -> bool:
        """下载单个模型文件"""
        name = model_info["name"]
        original_url = model_info["url"]
        directory = model_info["directory"]
        
        # 根据选择的镜像站转换URL
        url = self.convert_url_to_mirror(original_url)
        
        # 创建目标目录 - 使用绝对路径
        target_dir = Path(self.download_dir_var.get()) / directory
        target_dir.mkdir(parents=True, exist_ok=True)
        
        file_path = target_dir / name
        
        # 如果文件已存在且已验证，跳过
        current_status = self.model_status.get(name, "")
        if file_path.exists() and "已存在" in current_status:
            self.file_size_var.set(f"文件已存在: {self.format_file_size(file_path.stat().st_size)}")
            return True
        
        # 更新列表状态
        self.update_model_status(name, "下载中...")

        try:
            # 创建下载会话
            session = requests.Session()
            
            # 对于 ModelScope，需要特殊处理
            if "modelscope.cn" in url:
                # ModelScope 需要处理重定向
                response = session.get(url, allow_redirects=True, stream=True, timeout=30)
            else:
                response = session.get(url, stream=True, timeout=30)
            
            response.raise_for_status()
            
            # 获取文件大小
            total_size = int(response.headers.get('content-length', 0))
            self.file_size_var.set(f"文件大小: {self.format_file_size(total_size)}")
            
            # 更新模型大小信息
            if total_size > 0:
                self.model_sizes[name] = self.format_file_size(total_size)
                self.update_model_size_and_status(name, self.model_sizes[name], "下载中...")
            
            # 开始计时
            self.start_time = time.time()
            last_update_time = self.start_time
            downloaded = 0
            
            # 下载文件
            with open(file_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if not self.downloading:
                        return False
                        
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        
                        # 更新进度
                        progress = (downloaded / total_size) * 100 if total_size > 0 else 0
                        self.file_progress_var.set(progress)
                        
                        # 更新文件大小显示（带已下载大小）
                        if total_size > 0:
                            self.file_size_var.set(
                                f"文件大小: {self.format_file_size(downloaded)} / {self.format_file_size(total_size)}"
                            )
                        
                        # 计算并显示下载速度（每秒更新一次）
                        current_time = time.time()
                        if current_time - last_update_time >= 1.0:
                            elapsed_time = current_time - self.start_time
                            download_speed = downloaded / elapsed_time if elapsed_time > 0 else 0
                            self.speed_var.set(f"下载速度: {self.format_speed(download_speed)}")
                            last_update_time = current_time
                            
            # 下载完成后更新状态和大小
            final_size = file_path.stat().st_size
            self.model_sizes[name] = self.format_file_size(final_size)
            self.update_model_size_and_status(name, self.model_sizes[name], "已存在(已验证)")
                
            return True
            
        except Exception as e:
            print(f"下载失败 {name}: {str(e)}")
            # 删除可能已损坏的文件
            if file_path.exists():
                file_path.unlink()
            return False
    
    def update_model_status(self, model_name: str, status: str):
        """更新模型状态"""
        # 使用after方法确保在主线程中更新UI
        self.root.after(0, self._update_model_status, model_name, status)
    
    def _update_model_status(self, model_name: str, status: str):
        """在主线程中更新模型状态"""
        for item in self.tree.get_children():
            values = self.tree.item(item, "values")
            if values and values[0] == model_name:
                # 保持其他列不变，只更新状态列
                new_values = (values[0], values[1], values[2], status, values[4])
                self.tree.item(item, values=new_values)
                break
        # 强制刷新UI
        self.tree.update()
    
    def format_file_size(self, size_bytes):
        """格式化文件大小显示"""
        if size_bytes == 0:
            return "0 B"
        
        size_names = ["B", "KB", "MB", "GB", "TB"]
        i = 0
        while size_bytes >= 1024 and i < len(size_names) - 1:
            size_bytes /= 1024.0
            i += 1
        
        return f"{size_bytes:.2f} {size_names[i]}"
    
    def format_speed(self, speed_bytes_per_sec):
        """格式化下载速度显示"""
        if speed_bytes_per_sec == 0:
            return "0 B/s"
        
        speed_names = ["B/s", "KB/s", "MB/s", "GB/s"]
        i = 0
        while speed_bytes_per_sec >= 1024 and i < len(speed_names) - 1:
            speed_bytes_per_sec /= 1024.0
            i += 1
        
        return f"{speed_bytes_per_sec:.2f} {speed_names[i]}"

def main():
    root = tk.Tk()
    app = ComfyUIDownloaderGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()