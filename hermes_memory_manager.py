# -*- coding: utf-8 -*-
"""
Hermes Memory Manager v1.0 — 博导记忆全生命周期管理
===================================================
Hermes 统一管理所有Agent记忆：审核、合并、归档、统计、预警

核心职责:
  [Review] 草稿审核   — 扫描 pending_review 草稿，一键 approve/reject
  [Dashboard] Agent仪表盘 — 每个Agent的记忆数量、类型分布、最后活跃时间
  [Links] 关联发现   — 自动检测跨Agent关联记忆，建议合并
  [Cleanup] 记忆清理   — 过期/孤立/冗余记忆归档
  [Health] 健康报告   — 记忆库质量评分 + 增长趋势
  [Reflect] 趋势洞察   — 基于reflect的周期性深度分析

用法:
  python hermes_memory_manager.py dashboard   # Agent仪表盘
  python hermes_memory_manager.py review      # 审核待审草稿
  python hermes_memory_manager.py links       # 跨Agent关联发现
  python hermes_memory_manager.py health      # 记忆库健康报告
  python hermes_memory_manager.py cleanup     # 清理建议
"""

import sys
import io
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(
        sys.stdout.buffer, encoding='utf-8', errors='replace'
    )

import sys
import os
from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta
from typing import List, Dict, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from hermes_hindsight_client import (
    create_hermes_controller, HERMES_CONTROLLER_ID
)
import asyncio

TIANTUAN_AGENTS = [
    'HermesAgent', 'HYDAgent', 'GloAgent',
    'ContentAgent', 'WMAgent', 'CodeAgent', 'BenyAgent',
]


class HermesMemoryManager:
    """Hermes 博导记忆全生命周期管理器"""

    def __init__(self):
        self.client = create_hermes_controller()
        self.scan_time = datetime.now(timezone.utc)

    # ═══ 📊 Agent 仪表盘 ═══
    def dashboard(self) -> Dict:
        """每个Agent的记忆贡献统计"""
        print(f'\n{"="*65}')
        print(f' 天团 Agent 记忆仪表盘')
        print(f' 时间: {self.scan_time.strftime("%Y-%m-%d %H:%M")} UTC')
        print(f'{"="*65}')

        all_memories = self.client.recall('天团', max_tokens=8192)
        mem_list = [m.model_dump() if hasattr(m, 'model_dump') else m
                    for m in all_memories]

        # 按Agent分组
        agent_stats = defaultdict(lambda: {
            'count': 0, 'types': Counter(), 'last_seen': None,
            'drafts': 0, 'approved': 0,
        })

        for mem in mem_list:
            text = mem.get('text', '')
            mtype = mem.get('type', 'unknown')
            occurred = mem.get('occurred_start', '')

            # 识别来源Agent (多策略)
            detected_agent = 'unknown'

            # 策略1: 直接匹配Agent名
            for agent in TIANTUAN_AGENTS:
                if agent in text:
                    detected_agent = agent
                    break

            # 策略2: 间接推断
            if detected_agent == 'unknown':
                if 'hermes-boyu-controller' in text or '[REFLECT]' in text or '[博导]' in text:
                    detected_agent = 'HermesAgent'
                elif 'Obsidian' in text and '同步' in text:
                    detected_agent = 'HermesAgent'
                elif '天团' in text and ('集成' in text or 'v2.1' in text or 'v3.0' in text):
                    detected_agent = 'HermesAgent'
                elif 'Beny' in text and '批准' in text:
                    detected_agent = 'BenyAgent'
                elif 'SEO' in text or '关键词' in text or '热缩管' in text:
                    detected_agent = 'ContentAgent'

            stats = agent_stats[detected_agent]
            stats['count'] += 1
            stats['types'][mtype] += 1

            if occurred and (not stats['last_seen'] or
                             occurred > stats['last_seen']):
                stats['last_seen'] = occurred

            if 'draft' in text.lower() or 'pending_review' in text.lower():
                stats['drafts'] += 1
            if 'approved' in text.lower() or 'APPROVED' in text:
                stats['approved'] += 1

        # 打印仪表盘
        print(f'\n{"Agent":<18} {"记忆":<6} {"obs":<5} {"exp":<5} {"wld":<5} {"草稿":<5} {"审核":<5} {"最后活跃"}')
        print('-' * 65)

        total = 0
        for agent in sorted(agent_stats.keys()):
            s = agent_stats[agent]
            total += s['count']
            last = s['last_seen'][:10] if s['last_seen'] else '-'
            print(f'{agent:<18} {s["count"]:<6} '
                  f'{s["types"].get("observation",0):<5} '
                  f'{s["types"].get("experience",0):<5} '
                  f'{s["types"].get("world",0):<5} '
                  f'{s["drafts"]:<5} {s["approved"]:<5} {last}')

        print('-' * 65)
        print(f'{"总计":<18} {total:<6}')

        # 待审提醒
        pending = sum(s['drafts'] for s in agent_stats.values())
        if pending > 0:
            print(f'\n⚠️  待审草稿: {pending} 条 — 执行 review 审核')

        return {
            'total': total,
            'agents': dict(agent_stats),
            'pending_drafts': pending,
            'scan_time': self.scan_time.isoformat(),
        }

    async def adashboard(self) -> Dict:
        """Agent 仪表盘 (async) — 避免 MCP event loop 冲突"""
        all_memories = await self.client.arecall('天团', max_tokens=8192)
        mem_list = [m.model_dump() if hasattr(m, 'model_dump') else m
                    for m in all_memories]

        agent_stats = defaultdict(lambda: {
            'count': 0, 'types': Counter(), 'last_seen': None,
            'drafts': 0, 'approved': 0,
        })

        for mem in mem_list:
            text = mem.get('text', '')
            mtype = mem.get('type', 'unknown')
            occurred = mem.get('occurred_start', '')

            detected_agent = 'unknown'
            for agent in TIANTUAN_AGENTS:
                if agent in text:
                    detected_agent = agent
                    break

            if detected_agent == 'unknown':
                if 'hermes-boyu-controller' in text or '[REFLECT]' in text or '[博导]' in text:
                    detected_agent = 'HermesAgent'
                elif 'Obsidian' in text and '同步' in text:
                    detected_agent = 'HermesAgent'
                elif '天团' in text and ('集成' in text or 'v2.1' in text or 'v3.0' in text):
                    detected_agent = 'HermesAgent'
                elif 'Beny' in text and '批准' in text:
                    detected_agent = 'BenyAgent'
                elif 'SEO' in text or '关键词' in text or '热缩管' in text:
                    detected_agent = 'ContentAgent'

            stats = agent_stats[detected_agent]
            stats['count'] += 1
            stats['types'][mtype] += 1

            if occurred and (not stats['last_seen'] or
                             occurred > stats['last_seen']):
                stats['last_seen'] = occurred

            if 'draft' in text.lower() or 'pending_review' in text.lower():
                stats['drafts'] += 1
            if 'approved' in text.lower() or 'APPROVED' in text:
                stats['approved'] += 1

        total = sum(s['count'] for s in agent_stats.values())
        pending = sum(s['drafts'] for s in agent_stats.values())

        return {
            'total': total,
            'agents': dict(agent_stats),
            'pending_drafts': pending,
            'scan_time': self.scan_time.isoformat(),
        }

    # ═══ 📋 草稿审核 ═══
    def review_drafts(self, auto_approve: bool = False) -> List[Dict]:
        """扫描并审核待审草稿"""
        print(f'\n{"="*55}')
        print(f' Hermes 草稿审核 — hermes-boyu-controller')
        print(f'{"="*55}')

        drafts = self.client.recall(
            'pending_review hermes-boyu-controller draft',
            max_tokens=4096, include_drafts=True,
        )

        draft_list = [d.model_dump() if hasattr(d, 'model_dump') else d
                      for d in drafts if 'draft' in str(d).lower()]

        print(f'\n待审草稿: {len(draft_list)} 条\n')

        for i, d in enumerate(draft_list):
            text = d.get('text', '')[:150]
            mem_id = d.get('id', '?')[:12]
            occurred = d.get('occurred_start', '')[:19]
            print(f'  [{i+1}] {mem_id} | {occurred}')
            print(f'      {text}')
            print()

            if auto_approve:
                self._do_approve(text, mem_id)
                print(f'      -> APPROVED by hermes-boyu-controller\n')

        if not auto_approve and draft_list:
            print('操作: approve <num> | reject <num> <reason> | approve-all | skip')

        return draft_list

    def approve(self, draft_index: int):
        """审核通过指定草稿"""
        drafts = self._get_drafts()
        if 0 <= draft_index < len(drafts):
            text = drafts[draft_index].get('text', '')
            mid = drafts[draft_index].get('id', '')
            return self._do_approve(text, mid)
        return {'status': 'error', 'error': f'Invalid index: {draft_index}'}

    def reject(self, draft_index: int, reason: str):
        """拒绝指定草稿"""
        drafts = self._get_drafts()
        if 0 <= draft_index < len(drafts):
            text = drafts[draft_index].get('text', '')[:80]
            return self.client.retain(
                f'[REJECTED by {HERMES_CONTROLLER_ID}] '
                f'Reason: {reason} | Original: {text}'
            )
        return {'status': 'error', 'error': f'Invalid index: {draft_index}'}

    def approve_all(self):
        """一键通过所有草稿"""
        drafts = self._get_drafts()
        results = []
        for d in drafts:
            r = self._do_approve(d.get('text', ''), d.get('id', ''))
            results.append(r)
        print(f'\n审核完成: {len(results)} 条全部通过 | hermes-boyu-controller')
        return results

    def _get_drafts(self) -> List[Dict]:
        drafts = self.client.recall(
            'pending_review hermes-boyu-controller',
            max_tokens=4096, include_drafts=True,
        )
        return [d.model_dump() if hasattr(d, 'model_dump') else d
                for d in drafts if 'draft' in str(d).lower() or
                'pending_review' in str(d).lower()]

    def _do_approve(self, text: str, mem_id: str) -> Dict:
        """执行审核通过"""
        # 提取来源Agent
        source_agent = 'unknown'
        for agent in TIANTUAN_AGENTS:
            if agent in text:
                source_agent = agent
                break

        return self.client.retain(
            f'[APPROVED by {HERMES_CONTROLLER_ID}] '
            f'[source:{source_agent}] [original_id:{mem_id}] '
            f'{text.replace("[DRAFT]", "").replace("pending_review:hermes-boyu-controller", "")}'
        )

    # ═══ 🔗 跨Agent关联发现 ═══
    def find_links(self) -> List[Dict]:
        """自动发现跨Agent关联记忆"""
        print(f'\n{"="*55}')
        print(f' 跨Agent记忆关联分析')
        print(f'{"="*55}')

        all_memories = self.client.recall('天团', max_tokens=8192)
        mem_list = [m.model_dump() if hasattr(m, 'model_dump') else m
                    for m in all_memories]

        # 按Agent分组
        agent_mems = defaultdict(list)
        for mem in mem_list:
            text = mem.get('text', '')
            for agent in TIANTUAN_AGENTS:
                if agent in text:
                    agent_mems[agent].append(mem)
                    break

        # 检测关键词重叠 → 跨Agent关联
        KEYWORDS = {
            'ISO13485': ['质量管理', '质量手册', '医疗'],
            'Hindsight': ['记忆', '集成', '博导', 'v2.1', 'v3.0'],
            'Obsidian': ['地面真相', '备份', '快照'],
            'SEO': ['关键词', '热缩管', 'Google', '趋势'],
        }

        links = []
        for topic, kws in KEYWORDS.items():
            related_agents = set()
            for agent, mems in agent_mems.items():
                for m in mems:
                    text = m.get('text', '')
                    if any(kw in text for kw in kws):
                        related_agents.add(agent)

            if len(related_agents) > 1:
                links.append({
                    'topic': topic,
                    'agents': list(related_agents),
                    'keywords': kws,
                })

        # 打印结果
        if links:
            print(f'\n发现 {len(links)} 个跨Agent关联主题:\n')
            for link in links:
                agents_str = ' ↔ '.join(link['agents'])
                print(f'  🔗 {link["topic"]}')
                print(f'     涉及: {agents_str}')
                print()
        else:
            print('\n未发现跨Agent关联。')

        return links

    # ═══ 📈 健康报告 ═══
    def health_report(self) -> Dict:
        """记忆库健康评分"""
        print(f'\n{"="*55}')
        print(f' BenyAI Bank 健康报告')
        print(f'{"="*55}')

        all_memories = self.client.recall('天团', max_tokens=8192)
        mem_list = [m.model_dump() if hasattr(m, 'model_dump') else m
                    for m in all_memories]

        total = len(mem_list)
        type_dist = Counter(m.get('type', '?') for m in mem_list)

        # 评分维度
        scores = {}

        # 1. 观测/世界比例 — 理想: observation > world fact
        obs = type_dist.get('observation', 0)
        wld = type_dist.get('world', 0)
        scores['obs_world_ratio'] = min(100, int(obs / max(wld, 1) * 50))

        # 2. 经验比例 — 理想: 有经验记忆 (天团有在做事)
        exp = type_dist.get('experience', 0)
        scores['experience_ratio'] = min(100, int(exp / max(total, 1) * 100))

        # 3. 草稿比例 — 理想: 0草稿
        drafts = sum(1 for m in mem_list if 'draft' in str(m).lower())
        scores['draft_ratio'] = max(0, 100 - drafts * 10)

        # 4. Agent覆盖率 — 多少个Agent有记忆
        active_agents = set()
        for m in mem_list:
            text = m.get('text', '')
            for agent in TIANTUAN_AGENTS:
                if agent in text:
                    active_agents.add(agent)
        scores['agent_coverage'] = min(100,
            int(len(active_agents) / len(TIANTUAN_AGENTS) * 100))

        health = int(sum(scores.values()) / len(scores))

        # 打印报告
        print(f'\n  记忆总数: {total}')
        print(f'  类型分布: obs={obs} exp={exp} wld={wld}')
        print(f'  活跃Agent: {len(active_agents)}/{len(TIANTUAN_AGENTS)}')
        print(f'  待审草稿: {drafts}')
        rating = 'GOOD' if health >= 80 else ('WARN' if health >= 50 else 'POOR')
        print(f'\n  健康评分: {health}/100 [{rating}]')
        print(f'    - 观测/世界比: {scores["obs_world_ratio"]}/100')
        print(f'    - 经验比例:   {scores["experience_ratio"]}/100')
        print(f'    - 草稿清洁度: {scores["draft_ratio"]}/100')
        print(f'    - Agent覆盖:   {scores["agent_coverage"]}/100')

        # 建议
        print(f'\n  改进建议:')
        if scores['draft_ratio'] < 80:
            print(f'    ⚠️ 有 {drafts} 条待审草稿，执行 review 审核')
        if scores['agent_coverage'] < 100:
            missing = set(TIANTUAN_AGENTS) - active_agents
            print(f'    ⚠️ 以下Agent暂无记忆: {", ".join(missing)}')
        if obs < wld:
            print(f'    ⚠️ Observations < World Facts，建议增加具体工作记录')
        print(f'{"="*55}')

        return {
            'health': health,
            'scores': scores,
            'total': total,
            'type_distribution': dict(type_dist),
            'active_agents': list(active_agents),
            'drafts': drafts,
        }

    async def ahealth_report(self) -> Dict:
        """记忆库健康报告 (async) — 避免 MCP event loop 冲突"""
        all_memories = await self.client.arecall('天团', max_tokens=8192)
        mem_list = [m.model_dump() if hasattr(m, 'model_dump') else m
                    for m in all_memories]

        total = len(mem_list)
        type_dist = Counter(m.get('type', '?') for m in mem_list)

        scores = {}
        obs = type_dist.get('observation', 0)
        wld = type_dist.get('world', 0)
        scores['obs_world_ratio'] = min(100, int(obs / max(wld, 1) * 50))

        exp = type_dist.get('experience', 0)
        scores['experience_ratio'] = min(100, int(exp / max(total, 1) * 100))

        drafts = sum(1 for m in mem_list if 'draft' in str(m).lower())
        scores['draft_ratio'] = max(0, 100 - drafts * 10)

        active_agents = set()
        for m in mem_list:
            text = m.get('text', '')
            for agent in TIANTUAN_AGENTS:
                if agent in text:
                    active_agents.add(agent)
        scores['agent_coverage'] = min(100,
            int(len(active_agents) / len(TIANTUAN_AGENTS) * 100))

        health = int(sum(scores.values()) / len(scores))

        return {
            'health': health,
            'scores': scores,
            'total': total,
            'type_distribution': dict(type_dist),
            'active_agents': list(active_agents),
            'drafts': drafts,
        }

    # ═══ 🧹 清理建议 ═══
    def cleanup_suggestions(self) -> List[Dict]:
        """分析需要清理/合并/归档的记忆"""
        all_memories = self.client.recall('天团', max_tokens=8192)
        mem_list = [m.model_dump() if hasattr(m, 'model_dump') else m
                    for m in all_memories]

        suggestions = []

        # 检测近似重复 (相同agent + 相同主题)
        seen = {}
        for m in mem_list:
            text = m.get('text', '')[:80]
            mtype = m.get('type', '')
            # 提取原始来源Agent
            source = 'unknown'
            for agent in TIANTUAN_AGENTS:
                if agent in text:
                    source = agent
                    break

            key = f'{source}:{mtype}:{text[:40]}'
            if key in seen:
                suggestions.append({
                    'type': 'duplicate',
                    'memory_a': seen[key][:60],
                    'memory_b': text[:60],
                    'agent': source,
                })
            seen[key] = text

        if suggestions:
            print(f'\n🧹 清理建议: {len(suggestions)} 条')
            for i, s in enumerate(suggestions):
                print(f'\n  [{i+1}] 疑似重复 ({s["agent"]})')
                print(f'      A: {s["memory_a"]}...')
                print(f'      B: {s["memory_b"]}...')
        else:
            print(f'\n✅ 未发现需要清理的记忆')

        return suggestions

    def close(self):
        self.client.close()

    async def aclose(self):
        """Async close — 避免 MCP event loop 冲突"""
        await self.client.aclose()


# ============================================================
# CLI
# ============================================================
def main():
    if len(sys.argv) < 2:
        print('Hermes Memory Manager v1.0 — 博导记忆全生命周期管理')
        print()
        print('Commands:')
        print('  dashboard           - Agent记忆仪表盘')
        print('  review              - 查看待审草稿')
        print('  approve <n>         - 审核通过第n条草稿')
        print('  approve-all         - 一键审核全部草稿')
        print('  reject <n> <reason> - 拒绝第n条草稿')
        print('  links               - 跨Agent关联发现')
        print('  health              - 记忆库健康报告')
        print('  cleanup             - 清理建议')
        print('  full                - 全维度管理报告')
        return

    mgr = HermesMemoryManager()
    cmd = sys.argv[1].lower()

    try:
        if cmd == 'dashboard':
            mgr.dashboard()

        elif cmd == 'review':
            mgr.review_drafts()

        elif cmd == 'approve-all':
            mgr.approve_all()

        elif cmd == 'approve' and len(sys.argv) > 2:
            idx = int(sys.argv[2]) - 1
            mgr.approve(idx)

        elif cmd == 'reject' and len(sys.argv) > 3:
            idx = int(sys.argv[2]) - 1
            reason = ' '.join(sys.argv[3:])
            mgr.reject(idx, reason)

        elif cmd == 'links':
            mgr.find_links()

        elif cmd == 'health':
            mgr.health_report()

        elif cmd == 'cleanup':
            mgr.cleanup_suggestions()

        elif cmd == 'full':
            mgr.dashboard()
            mgr.health_report()
            mgr.find_links()
            mgr.cleanup_suggestions()
            mgr.review_drafts()

        else:
            print(f'Unknown: {cmd}')
    finally:
        mgr.close()


if __name__ == '__main__':
    main()
