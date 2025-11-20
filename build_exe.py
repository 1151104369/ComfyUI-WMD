#!/usr/bin/env python3
"""
ComfyUI 工作流模型下载器打包脚本
用于将Python脚本打包为Windows可执行文件(.exe)
"""

import os
import sys
from pathlib import Path
import subprocess
import shutil

def install_pyinstaller():
    """安装PyInstaller"""
    try:
        import PyInstaller
        print("PyInstaller已安装")
    except ImportError:
        print("正在安装PyInstaller...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])
        print("PyInstaller安装完成")

def build_executable():
    """构建可执行文件"""
    # 获取当前目录
    current_dir = Path(__file__).parent.absolute()
    script_path = current_dir / "comfyui_downloader_gui.py"
    
    if not script_path.exists():
        print(f"错误: 找不到脚本文件 {script_path}")
        return False
    
    print(f"正在打包脚本: {script_path}")
    
    # 构建命令
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",  # 不询问确认
        "--onedir",     # 打包到单个目录
        "--windowed",   # 窗口模式(无控制台)
        "--name", "ComfyUI-WMD",  # 可执行文件名改为ComfyUI-WMD
<<<<<<< HEAD
        "--icon", "app_icon.ico",  # 使用自定义图标
        "--add-data", "app_icon.ico;.",  # 添加图标文件到打包目录
=======
        "--icon", "NONE",  # 不使用图标
>>>>>>> 243eaa52a2752c94a13094706b1d7ec1b5515abf
        str(script_path)
    ]
    
    print("执行命令:", " ".join(cmd))
    
    try:
        # 执行打包命令
        result = subprocess.run(cmd, cwd=current_dir, capture_output=True, text=True)
        if result.returncode == 0:
            print("打包成功完成!")
            print("可执行文件位置:", current_dir / "dist" / "ComfyUI-WMD")
            return True
        else:
            print("打包失败:")
            print("stdout:", result.stdout)
            print("stderr:", result.stderr)
            return False
    except Exception as e:
        print(f"打包过程中出现错误: {e}")
        return False

def build_single_file():
    """构建单文件可执行文件"""
    # 获取当前目录
    current_dir = Path(__file__).parent.absolute()
    script_path = current_dir / "comfyui_downloader_gui.py"
    
    if not script_path.exists():
        print(f"错误: 找不到脚本文件 {script_path}")
        return False
    
    print(f"正在打包脚本为单文件: {script_path}")
    
    # 构建命令
    cmd = [
        sys.executable, "-m", "PyInstaller",
        "--noconfirm",   # 不询问确认
        "--onefile",     # 打包为单个文件
        "--windowed",    # 窗口模式(无控制台)
        "--name", "ComfyUI-WMD",  # 可执行文件名改为ComfyUI-WMD
<<<<<<< HEAD
        "--icon", "app_icon.ico",  # 使用自定义图标
        "--add-data", "app_icon.ico;.",  # 添加图标文件到打包目录
=======
        "--icon", "NONE",  # 不使用图标
>>>>>>> 243eaa52a2752c94a13094706b1d7ec1b5515abf
        str(script_path)
    ]
    
    print("执行命令:", " ".join(cmd))
    
    try:
        # 执行打包命令
        result = subprocess.run(cmd, cwd=current_dir, capture_output=True, text=True)
        if result.returncode == 0:
            print("打包成功完成!")
            print("可执行文件位置:", current_dir / "dist" / "ComfyUI-WMD.exe")
            return True
        else:
            print("打包失败:")
            print("stdout:", result.stdout)
            print("stderr:", result.stderr)
            return False
    except Exception as e:
        print(f"打包过程中出现错误: {e}")
        return False

def clean_build():
    """清理构建文件"""
    current_dir = Path(__file__).parent.absolute()
    
    # 删除build目录
    build_dir = current_dir / "build"
    if build_dir.exists():
        shutil.rmtree(build_dir)
        print(f"已删除 {build_dir}")
    
    # 删除spec文件
    spec_file = current_dir / "ComfyUI-WMD.spec"
    if spec_file.exists():
        spec_file.unlink()
        print(f"已删除 {spec_file}")

def main():
    """主函数"""
    print("ComfyUI 工作流模型下载器打包工具")
    print("=" * 40)
    
    # 检查是否安装了tkinter
    try:
        import tkinter
    except ImportError:
        print("警告: 未找到tkinter模块，可能无法正常运行GUI程序")
    
    # 安装PyInstaller
    install_pyinstaller()
    
    print("\n请选择打包选项:")
    print("1. 打包为目录模式(推荐，启动速度快)")
    print("2. 打包为单文件模式(文件小，启动稍慢)")
    print("3. 清理构建文件")
    print("4. 退出")
    
    choice = input("请输入选项 (1-4): ").strip()
    
    if choice == "1":
        if build_executable():
            print("\n目录模式打包完成!")
            print("运行文件位于: dist/ComfyUI-WMD/ComfyUI-WMD.exe")
        else:
            print("\n目录模式打包失败!")
    elif choice == "2":
        if build_single_file():
            print("\n单文件模式打包完成!")
            print("运行文件位于: dist/ComfyUI-WMD.exe")
        else:
            print("\n单文件模式打包失败!")
    elif choice == "3":
        clean_build()
        print("\n清理完成!")
    elif choice == "4":
        print("退出程序")
    else:
        print("无效选项")

if __name__ == "__main__":
    main()