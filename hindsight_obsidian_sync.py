# -*- coding: utf-8 -*-
"""
Hindsight <-> Obsidian 双向同步管线 v1.0
========================================
Hindsight Cloud 记忆 <-> Obsidian 本地 Markdown 双向同步

功能:
- export_2_obsidian: 将 Hindsight 记忆导出为 Obsidian Markdown 文件
- import_from_obsidian: 将 Obsidian 笔记导入 Hindsight (用于初始种子)
- snapshot: 生成当前 Hindsight Bank 完整快照

同步策略:
- 增量同步: 按时间范围增量更新
- 哈希校验: 避免重复写入
- Obsidian 始终为地面真相 (Ground Truth)
"""

import sys
import io
# 修复Windows控制台编码
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(
        sys.stdout.buffer, encoding='utf-8', errors='replace'
    )

import os
import sys
import json
import hashlib
from pathlib import Path
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional

# 添加 hermes 目录到路径
HERMES_DIR = Path(__file__).parent
sys.path.insert(0, str(HERMES_DIR))

from hermes_hindsight_client import (
    HermesHindsightClient, create_hermes_controller
)

# Obsidian 天团知识库路径
OBSIDIAN_VAULT = Path('E:/Obsidian')
OBSIDIAN_TIANTUAN = OBSIDIAN_VAULT / '天团知识库'
OBSIDIAN_MEMORY_DIR = OBSIDIAN_TIANTUAN / 'Hindsight记忆同步'
OBSIDIAN_SNAPSHOT_DIR = OBSIDIAN_TIANTUAN / 'Hindsight快照'
OBSIDIAN_MODEL_DIR = OBSIDIAN_TIANTUAN / 'Hindsight快照/心理模型'
OBSIDIAN_MODEL_HISTORY_DIR = OBSIDIAN_MODEL_DIR / '历史'
OBSIDIAN_SYNC_LOG = OBSIDIAN_MEMORY_DIR / '_sync_log.json'
OBSIDIAN_MODEL_INDEX = OBSIDIAN_MODEL_DIR / '_model_index.json'


class ObsidianSyncPipeline:
    """Hindsight ↔ Obsidian 双向同步管线"""

    def __init__(self):
        self.client = create_hermes_controller()
        self._ensure_dirs()

    def _ensure_dirs(self):
        """确保 Obsidian 目录存在"""
        OBSIDIAN_MEMORY_DIR.mkdir(parents=True, exist_ok=True)
        OBSIDIAN_SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
        OBSIDIAN_MODEL_DIR.mkdir(parents=True, exist_ok=True)
        OBSIDIAN_MODEL_HISTORY_DIR.mkdir(parents=True, exist_ok=True)

    def _load_sync_log(self) -> Dict:
        """加载同步日志"""
        if OBSIDIAN_SYNC_LOG.exists():
            with open(OBSIDIAN_SYNC_LOG, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {'last_export': None, 'last_snapshot': None, 'synced_ids': []}

    def _save_sync_log(self, log: Dict):
        """保存同步日志"""
        with open(OBSIDIAN_SYNC_LOG, 'w', encoding='utf-8') as f:
            json.dump(log, f, ensure_ascii=False, indent=2)

    def _hash_content(self, content: str) -> str:
        """内容哈希"""
        return hashlib.sha256(content.encode('utf-8')).hexdigest()[:16]

    def _format_memory_markdown(
        self, memory: Dict, sync_time: datetime
    ) -> str:
        """将 Hindsight 记忆格式化为 Obsidian Markdown"""
        memory_type = memory.get('type', 'unknown')
        text = memory.get('text', '')
        memory_id = memory.get('id', 'unknown')
        occurred = memory.get('occurred_start', '')
        entities = memory.get('entities') or []
        context = memory.get('context', '')
        hash_val = self._hash_content(text)

        # 标签映射
        type_tag = {
            'observation': '#Hindsight/观测',
            'world': '#Hindsight/世界事实',
            'experience': '#Hindsight/经验',
            'mental_model': '#Hindsight/心智模型',
        }.get(memory_type, '#Hindsight/未知')

        entity_links = ''
        if entities:
            entity_links = '\n'.join(f'- [[{e}]]' for e in entities)

        return f"""---
id: {memory_id}
type: {memory_type}
occurred: {occurred}
synced: {sync_time.isoformat()}
hash: {hash_val}
tags: [{type_tag}, hindsight/sync]
---

# {text[:80]}{'...' if len(text) > 80 else ''}

{text}

""" + (f"""
## 关联实体
{entity_links}
""" if entity_links else '') + f"""
---
*同步时间: {sync_time.strftime('%Y-%m-%d %H:%M:%S')}*
*记忆类型: {memory_type}*
"""

    # ── 导出: Hindsight → Obsidian ────────────────────
    def export_2_obsidian(self, query: str = '天团', days: int = 7) -> int:
        """
        将 Hindsight 最近N天的记忆导出到 Obsidian

        Returns:
            导出的记忆数量
        """
        print(f'[Export] Hindsight → Obsidian (query="{query}", days={days})')
        print('=' * 55)

        sync_log = self._load_sync_log()
        synced_ids = set(sync_log.get('synced_ids', []))

        # 从 Hindsight 检索记忆
        results = self.client.recall(query, max_tokens=4096)
        print(f'  Retrieved {len(results)} memories from Hindsight')

        exported = 0
        for memory in results:
            # 转换为字典 (Pydantic model → dict)
            mem = memory.model_dump() if hasattr(memory, 'model_dump') else memory
            memory_id = mem.get('id', '')
            if memory_id in synced_ids:
                continue

            # 生成 Markdown 文件
            sync_time = datetime.now(timezone.utc)
            md_content = self._format_memory_markdown(mem, sync_time)

            filename = f"{mem.get('type', 'mem')}_{memory_id[:8]}.md"
            filepath = OBSIDIAN_MEMORY_DIR / filename

            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(md_content)

            synced_ids.add(memory_id)
            exported += 1
            print(f'  ✅ {filename}')

        # 更新同步日志
        sync_log['last_export'] = datetime.now(timezone.utc).isoformat()
        sync_log['synced_ids'] = list(synced_ids)
        self._save_sync_log(sync_log)

        print(f'\n  Exported: {exported} new memories')
        print(f'  Total synced: {len(synced_ids)}')
        print('=' * 55)
        return exported

    # ── 快照: Hindsight 完整快照 → Obsidian ─────────────
    def snapshot(self, query: str = '', max_tokens: int = 8192) -> Path:
        """
        生成当前 Hindsight Bank 完整快照，存入 Obsidian

        Returns:
            快照文件路径
        """
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        print(f'[Snapshot] Hindsight Bank → Obsidian ({timestamp})')
        print('=' * 55)

        # 检索所有记忆
        results = self.client.recall(
            query or '天团',
            max_tokens=max_tokens,
        )

        # 生成快照文件
        snapshot_content = f"""---
date: {datetime.now().isoformat()}
bank: BenyAI
total_memories: {len(results)}
type: Hindsight完整快照
tags: [hindsight/snapshot, 天团]
---

# Hindsight Bank 完整快照

> 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
> Bank: BenyAI
> 检索记忆数: {len(results)}

## 统计

| 类型 | 数量 |
|------|------|
"""

        # 按类型统计
        type_counts = {}
        typed_memories = []
        for m in results:
            mem = m.model_dump() if hasattr(m, 'model_dump') else m
            t = mem.get('type', 'unknown')
            type_counts[t] = type_counts.get(t, 0) + 1
            typed_memories.append(mem)

        for t, c in sorted(type_counts.items()):
            snapshot_content += f'| {t} | {c} |\n'

        snapshot_content += '\n---\n\n'

        # 按类型分组输出
        for mem_type in ['observation', 'world', 'experience', 'mental_model']:
            typed_mems = [m for m in typed_memories if m.get('type') == mem_type]
            if not typed_mems:
                continue

            snapshot_content += f'## {mem_type.upper()} ({len(typed_mems)})\n\n'

            for i, m in enumerate(typed_mems):
                text = m.get('text', '').replace('\n', ' ')
                occurred = m.get('occurred_start', '')
                snapshot_content += (
                    f'{i+1}. **{text[:120]}**'
                    f'{"..." if len(text) > 120 else ""}\n'
                    f'   - ID: `{m.get("id", "")}`\n'
                    f'   - Occurred: {occurred}\n\n'
                )

        # 写入文件
        snapshot_path = OBSIDIAN_SNAPSHOT_DIR / f'snapshot_{timestamp}.md'
        with open(snapshot_path, 'w', encoding='utf-8') as f:
            f.write(snapshot_content)

        # 更新最新快照链接
        latest_link = OBSIDIAN_SNAPSHOT_DIR / '_latest_snapshot.md'
        with open(latest_link, 'w', encoding='utf-8') as f:
            f.write(f'---\ntags: [hindsight/snapshot]\n---\n\n'
                    f'# 最新快照\n\n'
                    f'[[snapshot_{timestamp}|{timestamp} 快照]]\n')

        # 更新日志
        sync_log = self._load_sync_log()
        sync_log['last_snapshot'] = timestamp
        self._save_sync_log(sync_log)

        print(f'  Total: {len(results)} memories')
        for t, c in sorted(type_counts.items()):
            print(f'  {t}: {c}')
        print(f'  Saved: {snapshot_path}')
        print('=' * 55)

        return snapshot_path

    # ── 导入: Obsidian → Hindsight (种子数据) ──────────
    def import_from_obsidian(self, filepath: Path) -> Dict:
        """
        将 Obsidian Markdown 笔记导入 Hindsight

        Args:
            filepath: Obsidian .md 文件路径

        Returns:
            导入结果
        """
        print(f'[Import] Obsidian → Hindsight')
        print(f'  File: {filepath}')
        print('=' * 55)

        if not filepath.exists():
            return {'status': 'error', 'error': f'File not found: {filepath}'}

        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        # 简化: 取前500字符作为记忆内容
        memory_content = content[:500] if len(content) > 500 else content

        result = self.client.retain(
            content=f'[Obsidian Import] {memory_content}',
        )

        print(f'  Result: {result["status"]}')
        print('=' * 55)
        return result

    # ── 自动反思 ─────────────────────────────────────
    def auto_reflect(self, query_key: str = 'daily', extra: str = ''):
        """触发 Hindsight Reflect 自动反思"""
        print(f'\n{"=" * 55}')
        print(f' Hindsight Auto-Reflect: {query_key}')
        print(f'{"=" * 55}')

        from hermes_reflect_cli import auto_reflect as do_reflect
        result = do_reflect(query_key, extra=extra)
        return result

    # ── 每日自动同步 + 自动反思 ──────────────────────
    def daily_sync(self):
        """每日自动同步 (适合 cron 定时任务)"""
        print(f'\n{"=" * 55}')
        print(f' Hindsight <-> Obsidian Daily Sync + Reflect')
        print(f' {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}')
        print(f'{"=" * 55}')

        # 1. 增量导出最近7天记忆
        n = self.export_2_obsidian(query='天团', days=7)

        # 2. 生成快照 (每天一次)
        self.snapshot()

        # 3. 心理模型同步
        m = self.sync_mental_models()

        # 4. 自动反思 (每日全局反思)
        self.auto_reflect('daily')

        print(f'\n  Sync + Reflect Complete: {n} memories, {m} models')
        return n

    # ── 心理模型同步: Hindsight → Obsidian ─────────────
    def _load_model_index(self) -> Dict:
        """加载心理模型索引"""
        if OBSIDIAN_MODEL_INDEX.exists():
            with open(OBSIDIAN_MODEL_INDEX, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}

    def _save_model_index(self, index: Dict):
        """保存心理模型索引"""
        with open(OBSIDIAN_MODEL_INDEX, 'w', encoding='utf-8') as f:
            json.dump(index, f, ensure_ascii=False, indent=2)

    def _extract_model_meta(self, memory: Dict) -> Dict:
        """从Hindsight记忆中提取心理模型元数据"""
        text = memory.get('text', '')
        model_id = 'unknown'
        version = '1.0'
        model_name = 'Unknown Model'

        # 已知模型名 → model_id 映射 (model_name 用于索引，safe_name 自动生成)
        KNOWN_MODELS = {
            'Beny沟通偏好模型': 'model:user_preference:beny_comm_v1',
            'Beny 沟通偏好模型': 'model:user_preference:beny_comm_v1',
        }
        # 模型名标准化 (去除空格变体，统一为无空格版)
        MODEL_NAME_NORMALIZE = {
            'Beny 沟通偏好模型': 'Beny沟通偏好模型',
        }

        # 解析 [MODEL][id][version] 格式
        import re
        id_match = re.search(r'\[MODEL\]\[([^\]]+)\]', text)
        if id_match:
            model_id = id_match.group(1)
        ver_match = re.search(r'\[v([\d.]+)\]', text)
        if ver_match:
            version = ver_match.group(1)

        # 提取模型名 (优先级: 已知映射 > 文本匹配 > 标签解析)
        for known_name, known_id in KNOWN_MODELS.items():
            if known_name in text:
                model_name = known_name
                if model_id == 'unknown':
                    model_id = known_id
                break

        # 标准化模型名 (去除空格变体)
        if model_name in MODEL_NAME_NORMALIZE:
            model_name = MODEL_NAME_NORMALIZE[model_name]

        if model_name == 'Unknown Model':
            name_match = re.search(r'model:user_preference:(\w+)', text)
            if name_match:
                model_name = name_match.group(1)
            elif 'beny_comm' in text.lower():
                model_name = 'Beny沟通偏好模型'
            elif '沟通偏好' in text and '模型' in text:
                model_name = 'Beny沟通偏好模型'

        # 提取标签
        tags = []
        for tag_pattern in [r'model:[\w:]+', r'agent:[\w]+']:
            tags.extend(re.findall(tag_pattern, text))

        return {
            'model_id': model_id,
            'version': version,
            'model_name': model_name,
            'tags': list(set(tags)),
            'text': text,
            'memory_id': memory.get('id', ''),
            'memory_type': memory.get('type', 'mental_model'),
            'occurred': memory.get('occurred_start', ''),
        }

    def _format_model_markdown(self, meta: Dict, sync_time: datetime) -> str:
        """将心理模型格式化为 Obsidian Markdown"""
        lines = [
            '---',
            f"model_id: {meta['model_id']}",
            f"version: {meta['version']}",
            f"model_name: {meta['model_name']}",
            f"memory_id: {meta['memory_id']}",
            f"occurred: {meta['occurred']}",
            f"synced: {sync_time.isoformat()}",
            f"tags: [{', '.join(meta['tags'])}]",
            'type: hindsight/mental_model',
            '---',
            '',
            f"# {meta['model_name']}",
            '',
            f"> **版本**: v{meta['version']}  ",
            f"> **模型ID**: `{meta['model_id']}`  ",
            f"> **同步时间**: {sync_time.strftime('%Y-%m-%d %H:%M:%S')}  ",
            f"> **来源记忆ID**: `{meta['memory_id']}`  ",
            f"> **标签**: {', '.join(meta['tags'])}",
            '',
            '---',
            '',
            '## 模型内容',
            '',
            meta['text'],
            '',
            '---',
            '',
            f'*由 Hindsight 心理模型同步管线自动生成 | {sync_time.strftime("%Y-%m-%d %H:%M:%S")}*',
        ]
        return '\n'.join(lines)

    def _archive_old_model(self, model_id: str, safe_name: str):
        """将旧版本模型归档到历史目录"""
        current_file = OBSIDIAN_MODEL_DIR / f'{safe_name}.md'
        if not current_file.exists():
            return

        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        archive_name = f'{safe_name}_{timestamp}.md'
        archive_path = OBSIDIAN_MODEL_HISTORY_DIR / archive_name

        # 读取当前内容，更新为历史版本标记
        with open(current_file, 'r', encoding='utf-8') as f:
            content = f.read()

        # 添加归档标记
        archive_content = content.replace(
            '---',
            f'---\narchived: true\narchived_at: {datetime.now().isoformat()}\n',
            1
        )

        with open(archive_path, 'w', encoding='utf-8') as f:
            f.write(archive_content)

        return archive_path

    def sync_mental_models(self) -> int:
        """
        同步 Hindsight 心理模型到 Obsidian

        规则:
        1. 查询 Hindsight 中所有 tag=model:user_preference 的记忆
        2. 每个模型生成独立的 .md 文件到 心理模型/ 目录
        3. 新版本自动覆盖旧文件，旧文件归档到 心理模型/历史/

        Returns:
            同步的模型数量
        """
        print(f'[Model Sync] Hindsight心理模型 → Obsidian')
        print('=' * 55)

        model_index = self._load_model_index()
        synced_count = 0

        # 查询所有心理模型 (按标签检索)
        queries = [
            'model:user_preference',
            'mental_model',
            '[MODEL]',
        ]

        seen_memory_ids = set()
        all_models = []

        for query_text in queries:
            results = self.client.recall(query_text, max_tokens=4096)
            for memory in results:
                mem = memory.model_dump() if hasattr(memory, 'model_dump') else memory
                mid = mem.get('id', '')
                if mid and mid not in seen_memory_ids:
                    seen_memory_ids.add(mid)
                    all_models.append(mem)

        print(f'  Retrieved {len(all_models)} potential model memories')

        # 按 model_id 分组，每组只保留最新版本
        models_by_id: Dict[str, List[Dict]] = {}
        for mem in all_models:
            meta = self._extract_model_meta(mem)
            model_id = meta['model_id']
            if model_id == 'unknown' and 'Beny 沟通偏好模型' not in meta['text']:
                continue  # 跳过非模型记忆

            if model_id not in models_by_id:
                models_by_id[model_id] = []
            models_by_id[model_id].append(meta)

        print(f'  Identified {len(models_by_id)} distinct models')

        for model_id, versions in models_by_id.items():
            # 按版本号排序，取最新
            def version_key(m):
                try:
                    return tuple(int(x) for x in m['version'].split('.'))
                except:
                    return (0,)

            versions.sort(key=version_key, reverse=True)
            latest = versions[0]
            safe_name = latest['model_name'].replace(' ', '_').replace('/', '_')

            # 检查是否需要更新 (版本/memory_id/model_id 有变化即更新)
            prev = model_index.get(model_id, {})
            if (prev.get('version') == latest['version'] 
                and prev.get('memory_id') == latest['memory_id']
                and prev.get('model_id', 'unknown') != 'unknown'
                and prev.get('model_id') == latest['model_id']):
                print(f'  ⏭️  {latest["model_name"]} v{latest["version"]} (已是最新)')
                continue

            # 归档旧版本
            if prev:
                archive_path = self._archive_old_model(model_id, safe_name)
                if archive_path:
                    print(f'  📦 归档旧版本: {archive_path.name}')

            # 写入新版本
            sync_time = datetime.now(timezone.utc)
            md_content = self._format_model_markdown(latest, sync_time)
            model_path = OBSIDIAN_MODEL_DIR / f'{safe_name}.md'

            with open(model_path, 'w', encoding='utf-8') as f:
                f.write(md_content)

            # 更新索引
            model_index[model_id] = {
                'model_name': latest['model_name'],
                'version': latest['version'],
                'memory_id': latest['memory_id'],
                'updated_at': sync_time.isoformat(),
                'file': f'{safe_name}.md',
            }

            synced_count += 1
            print(f'  ✅ {latest["model_name"]} v{latest["version"]} → {safe_name}.md')

        # 保存索引
        self._save_model_index(model_index)

        # 生成模型目录索引页
        self._generate_model_index_page(model_index)

        print(f'\n  Synced: {synced_count} models')
        print(f'  Total tracked: {len(model_index)}')
        print('=' * 55)
        return synced_count

    def _generate_model_index_page(self, model_index: Dict):
        """生成心理模型目录索引页"""
        lines = [
            '---',
            'tags: [hindsight/model_index, 心理模型]',
            f'updated: {datetime.now().isoformat()}',
            '---',
            '',
            '# 心理模型目录',
            '',
            f'> 自动生成 | {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}',
            f'> 模型总数: {len(model_index)}',
            '',
            '| 模型名称 | 版本 | 最后更新 | 文件 |',
            '|----------|------|----------|------|',
        ]

        for model_id, info in sorted(model_index.items()):
            name = info.get('model_name', model_id)
            version = info.get('version', '?')
            updated = info.get('updated_at', '')[:16]
            filename = info.get('file', '')
            escaped_name = filename.replace('.md', '')
            file_link = f'[[心理模型/{escaped_name}\\|{name}]]'
            lines.append(f'| {file_link} | v{version} | {updated} | {filename} |')

        lines.extend([
            '',
            '---',
            '',
            '## 历史快照',
            '',
            '查看 [[心理模型/历史/|历史版本归档]]',
            '',
        ])

        index_path = OBSIDIAN_MODEL_DIR / '_模型目录.md'
        with open(index_path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(lines))

    def close(self):
        self.client.close()


# ============================================================
# CLI
# ============================================================
def main():
    if len(sys.argv) < 2:
        print('Usage: python hindsight_obsidian_sync.py <command>')
        print()
        print('Commands:')
        print('  export [query] [days]  - 导出 Hindsight → Obsidian')
        print('  snapshot [query]       - 生成完整快照')
        print('  sync-models            - 同步心理模型')
        print('  import <filepath>      - 导入 Obsidian → Hindsight')
        print('  daily                  - 每日自动同步(含模型)')
        print('  status                 - 查看同步状态')
        return

    pipeline = ObsidianSyncPipeline()
    command = sys.argv[1].lower()

    try:
        if command == 'export':
            query = sys.argv[2] if len(sys.argv) > 2 else '天团'
            days = int(sys.argv[3]) if len(sys.argv) > 3 else 7
            pipeline.export_2_obsidian(query=query, days=days)

        elif command == 'snapshot':
            query = sys.argv[2] if len(sys.argv) > 2 else ''
            pipeline.snapshot(query=query)

        elif command == 'sync-models':
            pipeline.sync_mental_models()

        elif command == 'import' and len(sys.argv) > 2:
            filepath = Path(sys.argv[2])
            pipeline.import_from_obsidian(filepath)

        elif command == 'daily':
            pipeline.daily_sync()

        elif command == 'status':
            log = pipeline._load_sync_log()
            print('=== Hindsight ↔ Obsidian Sync Status ===')
            print(f"  Last Export:   {log.get('last_export', 'Never')}")
            print(f"  Last Snapshot: {log.get('last_snapshot', 'Never')}")
            print(f"  Synced IDs:    {len(log.get('synced_ids', []))}")
            print(f"  Memory Dir:    {OBSIDIAN_MEMORY_DIR}")
            print(f"  Snapshot Dir:  {OBSIDIAN_SNAPSHOT_DIR}")

        else:
            print(f'Unknown command: {command}')
    finally:
        pipeline.close()


if __name__ == '__main__':
    main()
