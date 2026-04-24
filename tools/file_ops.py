"""文件操作工具"""

import os
from pathlib import Path
from typing import List


def ensure_dir(path: str) -> None:
    """确保目录存在"""
    Path(path).mkdir(parents=True, exist_ok=True)


def save_file(path: str, content: str, encoding: str = "utf-8") -> None:
    """保存文件"""
    ensure_dir(os.path.dirname(path))
    with open(path, "w", encoding=encoding) as f:
        f.write(content)


def read_file(path: str, encoding: str = "utf-8") -> str:
    """读取文件"""
    with open(path, "r", encoding=encoding) as f:
        return f.read()


def list_files(directory: str, pattern: str = "*", recursive: bool = False) -> List[str]:
    """列出目录下的文件"""
    path = Path(directory)
    
    if recursive:
        return [str(f) for f in path.rglob(pattern)]
    else:
        return [str(f) for f in path.glob(pattern)]


def copy_file(src: str, dst: str) -> None:
    """复制文件"""
    import shutil
    ensure_dir(os.path.dirname(dst))
    shutil.copy2(src, dst)


def delete_file(path: str) -> None:
    """删除文件"""
    if os.path.exists(path):
        os.remove(path)


def file_exists(path: str) -> bool:
    """检查文件是否存在"""
    return os.path.exists(path)


def get_file_size(path: str) -> int:
    """获取文件大小（字节）"""
    return os.path.getsize(path) if file_exists(path) else 0