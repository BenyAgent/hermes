#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Migrate data from BenyAI Hermes to Native Hermes Agent
"""
import os
import sys

# 设置环境变量
os.environ['PYTHONIOENCODING'] = 'utf-8'

import json
import sqlite3
import hashlib
from pathlib import Path
from datetime import datetime

# 配置
HERMES_DIR = Path('c:/Users/Beny/.codebuddy/hermes')
NATIVE_DIR = HERMES_DIR / 'native'
DB_PATH = NATIVE_DIR / 'hermes.db'

def log(msg):
    try:
        print(msg)
    except:
        print(str(msg))

def init_database():
    """初始化数据库"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS persistent_memory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            category TEXT,
            tags TEXT,
            embedding_hash TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_accessed TIMESTAMP,
            access_count INTEGER DEFAULT 0
        )
    ''')
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS skills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE NOT NULL,
            description TEXT,
            code TEXT,
            trigger TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            usage_count INTEGER DEFAULT 0,
            success_rate REAL DEFAULT 0.0
        )
    ''')
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS learning_loop (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            experience TEXT,
            skill_created BOOLEAN,
            skill_name TEXT,
            result TEXT,
            improvement TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()
    log(f"[OK] Database initialized: {DB_PATH}")

def store_memory(conn, content, category, tags):
    """存储记忆"""
    c = conn.cursor()
    c.execute('''
        INSERT INTO persistent_memory (content, category, tags, embedding_hash)
        VALUES (?, ?, ?, ?)
    ''', (content, category, json.dumps(tags) if tags else None, hashlib.md5(content.encode()).hexdigest()))
    conn.commit()
    return c.lastrowid

def create_skill(conn, name, description, code, trigger):
    """创建技能"""
    c = conn.cursor()
    c.execute('''
        INSERT OR REPLACE INTO skills (name, description, code, trigger)
        VALUES (?, ?, ?, ?)
    ''', (name, description, code, trigger))
    conn.commit()
    
    # 保存技能文件
    skill_file = NATIVE_DIR / 'skills' / f"{name}.py"
    skill_file.parent.mkdir(parents=True, exist_ok=True)
    skill_file.write_text(code, encoding='utf-8')
    
    return c.lastrowid

def record_experience(conn, experience, skill_created=False, skill_name=None, result=None):
    """记录经验"""
    c = conn.cursor()
    c.execute('''
        INSERT INTO learning_loop (experience, skill_created, skill_name, result)
        VALUES (?, ?, ?, ?)
    ''', (experience, skill_created, skill_name, result))
    conn.commit()

def load_benyai_memories():
    """加载 BenyAI Hermes 记忆"""
    memories = []
    
    files = [
        ('E:/Obsidian/04-HermesAgent-记忆中枢/Agent配置/使命说明书.md', 'mission', ['使命', '核心职责']),
        ('E:/Obsidian/04-HermesAgent-记忆中枢/共享记忆/Beny核心底线指令.md', 'rules', ['底线', '指令']),
        ('E:/Obsidian/04-HermesAgent-记忆中枢/共享记忆/最新归档摘要.md', 'archive', ['归档']),
        ('E:/Obsidian/04-HermesAgent-记忆中枢/Agent配置/SKILL.md', 'skills', ['技能', '协议']),
    ]
    
    for path, cat, tags in files:
        p = Path(path)
        if p.exists():
            try:
                content = p.read_text(encoding='utf-8')
                memories.append({'content': content, 'category': cat, 'tags': tags})
                log(f"[+] Loaded: {p.name}")
            except Exception as e:
                log(f"[!] Failed to load {p.name}: {e}")
    
    return memories

def main():
    log("=" * 60)
    log("BenyAI Hermes -> Native Hermes Migration")
    log("=" * 60)
    
    # 确保目录存在
    NATIVE_DIR.mkdir(parents=True, exist_ok=True)
    (NATIVE_DIR / 'skills').mkdir(parents=True, exist_ok=True)
    
    # 初始化数据库
    init_database()
    
    conn = sqlite3.connect(DB_PATH)
    
    # 加载并迁移记忆
    memories = load_benyai_memories()
    log(f"\n[*] Found {len(memories)} memories from BenyAI Hermes")
    
    for mem in memories:
        store_memory(conn, mem['content'], mem['category'], mem['tags'])
    
    # 创建迁移后的技能
    skills = [
        ('beny_T0_T7_protocol', 'T0-T7 紧急分级协议', '紧急任务分级处理系统', 'T0|T1|T2|T3|T4|T5|T6|T7|紧急'),
        ('beny_archive_workflow', '任务归档完整流程', '任务完成后的归档流程', '归档|完成|闭环'),
        ('beny_circuit_breaker', '三级熔断应急机制', '系统熔断降级处理', '熔断|应急|降级'),
    ]
    
    log(f"\n[*] Creating {len(skills)} migrated skills...")
    for name, desc, code, trigger in skills:
        create_skill(conn, name, desc, code, trigger)
        log(f"  - {name}")
    
    # 记录迁移经验
    record_experience(conn, "Migration from BenyAI Hermes to Native Hermes", True, "data_migration", "success")
    
    # 统计
    c = conn.cursor()
    c.execute('SELECT COUNT(*) FROM persistent_memory')
    mem_count = c.fetchone()[0]
    c.execute('SELECT COUNT(*) FROM skills')
    skill_count = c.fetchone()[0]
    
    conn.close()
    
    log("\n" + "=" * 60)
    log("Migration Complete!")
    log("=" * 60)
    log(f"  Memories: {mem_count}")
    log(f"  Skills: {skill_count}")
    log(f"  DB: {DB_PATH}")
    log("=" * 60)

if __name__ == '__main__':
    main()
