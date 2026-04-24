"""Git 操作工具"""

import subprocess
from pathlib import Path


def run_git_command(args: list[str], cwd: str = ".") -> subprocess.CompletedProcess:
    """运行 git 命令"""
    try:
        return subprocess.run(
            ["git"] + args,
            cwd=cwd,
            capture_output=True,
            text=True,
            check=True,
        )
    except subprocess.CalledProcessError as e:
        return e


def init_repo(path: str = ".") -> bool:
    """初始化 Git 仓库"""
    result = run_git_command(["init"], cwd=path)
    return result.returncode == 0


def add_all(path: str = ".") -> bool:
    """git add ."""
    result = run_git_command(["add", "."], cwd=path)
    return result.returncode == 0


def commit(message: str, path: str = ".") -> str:
    """提交更改"""
    result = run_git_command(["commit", "-m", message], cwd=path)
    if result.returncode == 0:
        return result.stdout
    return result.stderr


def get_status(path: str = ".") -> str:
    """获取 git 状态"""
    result = run_git_command(["status", "--porcelain"], cwd=path)
    return result.stdout


def get_current_branch(path: str = ".") -> str:
    """获取当前分支"""
    result = run_git_command(["branch", "--show-current"], cwd=path)
    return result.stdout.strip()


def log(n: int = 10, path: str = ".") -> str:
    """获取最近的提交日志"""
    result = run_git_command(["log", f"-{n}", "--oneline"], cwd=path)
    return result.stdout