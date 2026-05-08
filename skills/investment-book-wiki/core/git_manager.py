"""
Git 管理器 - 版本控制
"""
import os
import subprocess


def git_commit(message: str):
    """
    Git 提交
    
    Args:
        message: 提交信息
    """
    os.system("git add .")
    os.system(f'git commit -m "{message}"')


def git_history(limit: int = 10):
    """
    查看提交历史
    
    Args:
        limit: 显示条数
    """
    os.system(f"git log --oneline -n {limit}")


def git_rollback(commit_hash: str):
    """
    回滚到指定版本
    
    Args:
        commit_hash: 提交哈希
    """
    os.system(f"git checkout {commit_hash}")


def git_diff(commit1: str = None, commit2: str = None):
    """
    查看差异
    
    Args:
        commit1: 提交1（可选）
        commit2: 提交2（可选）
    """
    if commit1 and commit2:
        os.system(f"git diff {commit1} {commit2}")
    elif commit1:
        os.system(f"git diff {commit1}")
    else:
        os.system("git diff")
