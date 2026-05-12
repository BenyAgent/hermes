# -*- coding: utf-8 -*-
"""
Native Hermes Agent - Python Implementation
Based on Nous Research Hermes Agent Architecture

Core Capabilities:
- Three-tier Memory System (Persistent, Procedural, User Model)
- Closure Learning Loop (Experience -> Skills -> Improvement)
- Self-evolution Mechanism
"""
import sys
import io
try:
    if sys.stdout.buffer and not sys.stdout.closed:
        sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
    if sys.stderr.buffer and not sys.stderr.closed:
        sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')
except:
    pass

import os
import json
import sqlite3
import asyncio
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any
import hashlib

# ============================================================
# 配置
# ============================================================
HERMES_DIR = Path(os.environ.get('HERMES_HOME', 'c:/Users/Beny/.codebuddy/hermes'))
NATIVE_DIR = HERMES_DIR / 'native'
MEMORY_DIR = NATIVE_DIR / 'memory'
SKILLS_DIR = NATIVE_DIR / 'skills'
DB_PATH = NATIVE_DIR / 'hermes.db'

# 确保目录存在
NATIVE_DIR.mkdir(parents=True, exist_ok=True)
MEMORY_DIR.mkdir(parents=True, exist_ok=True)
SKILLS_DIR.mkdir(parents=True, exist_ok=True)

# ============================================================
# 数据库初始化
# ============================================================
def init_database():
    """初始化 Hermes 数据库"""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # 持久记忆表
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
    
    # 程序记忆表 (技能)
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
    
    # 用户模型表
    c.execute('''
        CREATE TABLE IF NOT EXISTS user_model (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT UNIQUE,
            preferences TEXT,
            patterns TEXT,
            updated_at TIMESTAMP
        )
    ''')
    
    # 学习闭环表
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
    
    # FTS5 全文搜索
    c.execute('''
        CREATE VIRTUAL TABLE IF NOT EXISTS memory_fts USING fts5(
            content, category, tags, content=persistent_memory, content_rowid=id
        )
    ''')
    
    conn.commit()
    conn.close()
    print(f"✅ 数据库初始化完成: {DB_PATH}")

# ============================================================
# 三层记忆系统
# ============================================================
class MemorySystem:
    """三层记忆系统"""
    
    def __init__(self):
        self.conn = sqlite3.connect(DB_PATH)
    
    def store_memory(self, content: str, category: str = None, tags: List[str] = None):
        """存储持久记忆"""
        c = self.conn.cursor()
        c.execute('''
            INSERT INTO persistent_memory (content, category, tags, embedding_hash)
            VALUES (?, ?, ?, ?)
        ''', (content, category, json.dumps(tags) if tags else None, hashlib.md5(content.encode()).hexdigest()))
        self.conn.commit()
        
        # 同步到 FTS
        c.execute('''
            INSERT INTO memory_fts(rowid, content, category, tags)
            SELECT id, content, category, tags FROM persistent_memory WHERE id = last_insert_rowid()
        ''')
        self.conn.commit()
        
        return c.lastrowid
    
    def recall_memory(self, query: str, limit: int = 5) -> List[Dict]:
        """回忆记忆 (FTS5 搜索)"""
        c = self.conn.cursor()
        c.execute('''
            SELECT p.id, p.content, p.category, p.tags, p.created_at
            FROM persistent_memory p
            JOIN memory_fts f ON p.id = f.rowid
            WHERE memory_fts MATCH ?
            ORDER BY rank
            LIMIT ?
        ''', (query, limit))
        
        results = []
        for row in c.fetchall():
            results.append({
                'id': row[0],
                'content': row[1],
                'category': row[2],
                'tags': json.loads(row[3]) if row[3] else [],
                'created_at': row[4]
            })
        
        # 更新访问统计
        for r in results:
            c.execute('UPDATE persistent_memory SET access_count = access_count + 1, last_accessed = CURRENT_TIMESTAMP WHERE id = ?', (r['id'],))
        self.conn.commit()
        
        return results
    
    def get_all_memories(self, category: str = None) -> List[Dict]:
        """获取所有记忆"""
        c = self.conn.cursor()
        if category:
            c.execute('SELECT * FROM persistent_memory WHERE category = ? ORDER BY created_at DESC', (category,))
        else:
            c.execute('SELECT * FROM persistent_memory ORDER BY created_at DESC')
        
        return [dict(zip([col[0] for col in c.description], row)) for row in c.fetchall()]
    
    def close(self):
        self.conn.close()

# ============================================================
# 技能系统
# ============================================================
class SkillSystem:
    """技能创建与管理系统"""
    
    def __init__(self):
        self.conn = sqlite3.connect(DB_PATH)
    
    def create_skill(self, name: str, description: str, code: str, trigger: str):
        """创建新技能"""
        c = self.conn.cursor()
        c.execute('''
            INSERT OR REPLACE INTO skills (name, description, code, trigger)
            VALUES (?, ?, ?, ?)
        ''', (name, description, code, trigger))
        self.conn.commit()
        
        # 保存技能文件
        skill_file = SKILLS_DIR / f"{name}.py"
        skill_file.write_text(code, encoding='utf-8')
        
        return c.lastrowid
    
    def get_skill(self, name: str) -> Optional[Dict]:
        """获取技能"""
        c = self.conn.cursor()
        c.execute('SELECT * FROM skills WHERE name = ?', (name,))
        row = c.fetchone()
        if row:
            return dict(zip([col[0] for col in c.description], row))
        return None
    
    def list_skills(self) -> List[Dict]:
        """列出所有技能"""
        c = self.conn.cursor()
        c.execute('SELECT id, name, description, trigger, usage_count, success_rate FROM skills ORDER BY usage_count DESC')
        return [dict(zip([col[0] for col in c.description], row)) for row in c.fetchall()]
    
    def update_skill_stats(self, name: str, success: bool):
        """更新技能统计"""
        c = self.conn.cursor()
        c.execute('UPDATE skills SET usage_count = usage_count + 1 WHERE name = ?', (name,))
        if success:
            c.execute('UPDATE skills SET success_rate = (success_rate * usage_count + 1) / usage_count WHERE name = ?', (name,))
        self.conn.commit()
    
    def close(self):
        self.conn.close()

# ============================================================
# 用户模型系统
# ============================================================
class UserModelSystem:
    """用户模型系统"""
    
    def __init__(self):
        self.conn = sqlite3.connect(DB_PATH)
    
    def update_user_model(self, user_id: str, preferences: Dict, patterns: Dict):
        """更新用户模型"""
        c = self.conn.cursor()
        c.execute('''
            INSERT OR REPLACE INTO user_model (user_id, preferences, patterns, updated_at)
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
        ''', (user_id, json.dumps(preferences), json.dumps(patterns)))
        self.conn.commit()
    
    def get_user_model(self, user_id: str) -> Optional[Dict]:
        """获取用户模型"""
        c = self.conn.cursor()
        c.execute('SELECT * FROM user_model WHERE user_id = ?', (user_id,))
        row = c.fetchone()
        if row:
            return dict(zip([col[0] for col in c.description], row))
        return None
    
    def close(self):
        self.conn.close()

# ============================================================
# 闭环学习系统
# ============================================================
class LearningLoop:
    """闭环学习系统"""
    
    def __init__(self):
        self.conn = sqlite3.connect(DB_PATH)
    
    def record_experience(self, experience: str, skill_created: bool = False, skill_name: str = None, result: str = None):
        """记录经验"""
        c = self.conn.cursor()
        c.execute('''
            INSERT INTO learning_loop (experience, skill_created, skill_name, result)
            VALUES (?, ?, ?, ?)
        ''', (experience, skill_created, skill_name, result))
        self.conn.commit()
        return c.lastrowid
    
    def analyze_and_improve(self) -> List[Dict]:
        """分析经验并提出改进建议"""
        c = self.conn.cursor()
        
        # 分析低成功率技能
        c.execute('SELECT name, success_rate, usage_count FROM skills WHERE usage_count > 3 ORDER BY success_rate ASC LIMIT 5')
        low_performers = c.fetchall()
        
        # 分析高频模式
        c.execute('''
            SELECT substr(content, 1, 50) as pattern, COUNT(*) as count
            FROM persistent_memory
            GROUP BY pattern
            ORDER BY count DESC
            LIMIT 10
        ''')
        patterns = c.fetchall()
        
        return {
            'low_performers': [{'name': n, 'rate': r, 'uses': u} for n, r, u in low_performers],
            'patterns': [{'pattern': p, 'count': c} for p, c in patterns]
        }
    
    def get_learning_history(self, limit: int = 20) -> List[Dict]:
        """获取学习历史"""
        c = self.conn.cursor()
        c.execute('SELECT * FROM learning_loop ORDER BY created_at DESC LIMIT ?', (limit,))
        return [dict(zip([col[0] for col in c.description], row)) for row in c.fetchall()]
    
    def close(self):
        self.conn.close()

# ============================================================
# 原生 Hermes Agent 核心
# ============================================================
class NativeHermesAgent:
    """原生 Hermes Agent"""
    
    def __init__(self):
        self.name = "Hermes"
        self.version = "1.0.0-native"
        self.source = "Nous Research Architecture"
        self.memory = MemorySystem()
        self.skills = SkillSystem()
        self.user_model = UserModelSystem()
        self.learning = LearningLoop()
        self.status = "initialized"
        
        print(f"\n{'='*60}")
        print(f"🔮 Native Hermes Agent Initialized")
        print(f"{'='*60}")
        print(f"Name: {self.name}")
        print(f"Version: {self.version}")
        print(f"Source: {self.source}")
        print(f"Memory DB: {DB_PATH}")
        print(f"Status: {self.status}")
        print(f"{'='*60}\n")
    
    def migrate_from_benyaix(self, memories: List[Dict], skills: List[Dict]):
        """从 BenyAI Hermes 迁移记忆和技能"""
        print("\n📦 迁移 BenyAI Hermes 数据...")
        
        # 迁移记忆
        for mem in memories:
            self.memory.store_memory(
                content=mem.get('content', ''),
                category=mem.get('category', 'migrated'),
                tags=mem.get('tags', ['migrated'])
            )
        
        # 迁移技能
        for skill in skills:
            self.skills.create_skill(
                name=f"beny_{skill.get('name', 'unknown')}",
                description=skill.get('description', 'Migrated from BenyAI Hermes'),
                code=skill.get('code', '# Migrated skill'),
                trigger=skill.get('trigger', '')
            )
        
        print(f"✅ 迁移完成: {len(memories)} 条记忆, {len(skills)} 个技能")
    
    def learn_from_experience(self, experience: str, outcome: str):
        """从经验学习"""
        self.learning.record_experience(experience, result=outcome)
        
        # 检查是否需要创建新技能
        improvements = self.learning.analyze_and_improve()
        
        return improvements
    
    def think(self, prompt: str) -> str:
        """Hermes 思考"""
        # 回忆相关记忆
        relevant = self.memory.recall_memory(prompt)
        
        # 获取用户模型
        user = self.user_model.get_user_model('default')
        
        # 构建上下文
        context = {
            'prompt': prompt,
            'relevant_memories': relevant,
            'user_model': user,
            'skills': self.skills.list_skills()[:5]
        }
        
        return json.dumps(context, ensure_ascii=False, indent=2)
    
    def status_report(self) -> Dict:
        """状态报告"""
        return {
            'name': self.name,
            'version': self.version,
            'source': self.source,
            'status': self.status,
            'memory_count': len(self.memory.get_all_memories()),
            'skill_count': len(self.skills.list_skills()),
            'db_path': str(DB_PATH)
        }
    
    def shutdown(self):
        """关闭 Hermes"""
        self.memory.close()
        self.skills.close()
        self.user_model.close()
        self.learning.close()
        self.status = "shutdown"
        try:
            print("[Hermes] Agent shutdown complete")
        except:
            pass

# ============================================================
# 主程序
# ============================================================
def main():
    import sys
    
    if len(sys.argv) < 2:
        print("用法: python native_hermes.py <command>")
        print("命令:")
        print("  init       - 初始化数据库")
        print("  status     - 显示状态")
        print("  memory     - 管理记忆")
        print("  skills     - 管理技能")
        print("  migrate    - 迁移数据")
        print("  think      - 测试思考")
        sys.exit(1)
    
    command = sys.argv[1]
    
    if command == 'init':
        init_database()
        agent = NativeHermesAgent()
        agent.shutdown()
        
    elif command == 'status':
        agent = NativeHermesAgent()
        status = agent.status_report()
        print(json.dumps(status, indent=2, ensure_ascii=False))
        agent.shutdown()
        
    elif command == 'memory':
        agent = NativeHermesAgent()
        if len(sys.argv) > 2 and sys.argv[2] == 'list':
            memories = agent.memory.get_all_memories()
            print(f"\n📚 记忆列表 ({len(memories)} 条):")
            for m in memories:
                print(f"  [{m['id']}] {m['content'][:60]}...")
        else:
            print("用法: python native_hermes.py memory list")
        agent.shutdown()
        
    elif command == 'skills':
        agent = NativeHermesAgent()
        skills = agent.skills.list_skills()
        print(f"\n🛠️ 技能列表 ({len(skills)} 个):")
        for s in skills:
            print(f"  [{s['name']}] {s['description'][:50]}... (使用: {s['usage_count']})")
        agent.shutdown()
        
    elif command == 'migrate':
        print("准备迁移...")
        # 这里可以添加迁移逻辑
        agent = NativeHermesAgent()
        agent.shutdown()
        
    elif command == 'think':
        prompt = sys.argv[2] if len(sys.argv) > 2 else "Hello Hermes"
        agent = NativeHermesAgent()
        result = agent.think(prompt)
        print(f"\n🧠 Hermes 思考结果:")
        print(result)
        agent.shutdown()
        
    else:
        print(f"未知命令: {command}")

if __name__ == '__main__':
    main()
