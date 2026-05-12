"""
Beny 沟通偏好模型 v1.0 — Hindsight 心理模型
============================================
模型ID: model:user_preference:beny_comm_v1
标签: model:user_preference, agent:BenyAgent, hermes-boyu-controller
权限: 全Agent可调用 (recall), 仅Hermes可修改/更新 (retain)
自动更新: 当新记忆中出现沟通偏好相关内容时，触发模型迭代检查

提炼来源:
  - Hindsight BenyAI Bank 全量记忆 (33条, 2026-05-07)
  - system prompt 天团记忆 (26条)
  - Hindsight Reflect 主题分析 (2026-05-07T14:42 UTC)
  - 天团启动协议 v2.0
  - 核心制度文件 (2026-04-30)
"""

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import List, Dict, Optional, Set
import json
import os

MODEL_VERSION = "1.0"
MODEL_ID = "model:user_preference:beny_comm_v1"
MODEL_TAGS = ["model:user_preference", "agent:BenyAgent", "hermes-boyu-controller"]
OBSIDIAN_LINK = "[[天团/架构决策/Beny沟通偏好模型]]"


# ═══════════════════════════════════════════════════════════
# 1. 沟通风格画像
# ═══════════════════════════════════════════════════════════

class CommunicationStyle(Enum):
    """Beny的沟通风格维度"""
    DECISION_ORIENTED = "决策导向"       # 以决策为交互核心
    RESULTS_ORIENTED = "结果导向"        # 关注执行结果而非过程
    CONCISE_PRECISE = "简洁精准"         # 极简表达，拒绝冗余
    STRUCTURED = "结构化"                # 偏好层级分明的信息组织
    CLOSED_LOOP = "闭环完整"             # 要求任务有始有终


@dataclass
class BenyCommProfile:
    """
    Beny 沟通风格完整画像

    基于 Hindsight 全量记忆提炼，每次 reflect 后自动迭代
    """

    # ── 基础特征 ──
    version: str = MODEL_VERSION
    model_id: str = MODEL_ID
    generated_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    last_updated: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    source_memories_count: int = 33

    # ── 沟通风格 ──
    primary_language: str = "zh-CN"           # 主语言：简体中文
    secondary_language: str = "en-US"         # 副语言：英文（仅限GLO/CT等海外业务场景）
    preferred_pronouns: str = "你/Beny"       # 指代偏好
    tone_preference: str = "专业、直接、不啰嗦"  # 语气偏好
    emoji_policy: str = "禁止主动使用emoji（除非Beny先使用）"

    # ── 交互模式 ──
    summon_pattern: str = "@AgentName"        # Agent召唤模式
    decision_authority: str = "Beny最终决策"   # 决策权威
    approval_pattern: str = "Beny批准/确认"    # 批准模式
    question_preference: str = "判断题 > 选择题 > 开放题"
    # ↑ Beny 偏好可快速决策的信息形式，最讨厌冗长无结论的开放问题

    # ── 信息密度 ──
    max_response_length: str = "精简优先，长回复须有明确价值"
    detail_preference: str = "关键路径 > 全部细节"
    format_preference: List[str] = field(default_factory=lambda: [
        "结构化列表 > 散文段落",
        "数据/事实 > 推测/假设",
        "结论先行 > 背景铺垫",
    ])

    # ── 工作节奏 ──
    async_preference: str = "异步为主，同步为辅"
    response_expectation: str = "立即行动 > 等待确认"
    multi_turn_policy: str = "单轮最多1次复查，禁止反复多轮"

    def to_dict(self) -> Dict:
        return {
            'version': self.version,
            'model_id': self.model_id,
            'generated_at': self.generated_at,
            'last_updated': self.last_updated,
            'source_memories_count': self.source_memories_count,
            'primary_language': self.primary_language,
            'secondary_language': self.secondary_language,
            'preferred_pronouns': self.preferred_pronouns,
            'tone_preference': self.tone_preference,
            'emoji_policy': self.emoji_policy,
            'summon_pattern': self.summon_pattern,
            'decision_authority': self.decision_authority,
            'approval_pattern': self.approval_pattern,
            'question_preference': self.question_preference,
            'max_response_length': self.max_response_length,
            'detail_preference': self.detail_preference,
            'format_preference': self.format_preference,
            'async_preference': self.async_preference,
            'response_expectation': self.response_expectation,
            'multi_turn_policy': self.multi_turn_policy,
        }


# ═══════════════════════════════════════════════════════════
# 2. 业务优先级
# ═══════════════════════════════════════════════════════════

@dataclass
class BusinessPriority:
    """Beny 的业务优先级排序"""
    # 从Hindsight全量记忆提炼，按权重排序 (权重和=1.0)

    priorities: List[Dict] = field(default_factory=lambda: [
        {
            'rank': 1,
            'domain': '天团治理自动化',
            'weight': 0.25,
            'description': '质量管理体系自动化、Agent协作流程标准化、记忆系统完整性',
            'key_files': [
                'ISO13485_质量管理体系_惠州云鼎',
                'IATF16949_质量管理体系_惠州云鼎',
                'Hindsight 记忆系统 v3.0',
                '天团启动协议 v2.0',
            ],
            'status': 'ACTIVE',
        },
        {
            'rank': 2,
            'domain': 'GLO 网站运营',
            'weight': 0.20,
            'description': 'glohst.com/Globalhst.com SEO/GEO优化、产品展示、锚点填充',
            'key_files': [
                'E:/Obsidian/02-GloHST-网站运营/',
            ],
            'status': 'ACTIVE',
        },
        {
            'rank': 3,
            'domain': 'HYD 质量管理体系',
            'weight': 0.20,
            'description': 'ISO13485 + IATF16949 双体系维护，604文件编号统一',
            'key_files': [
                'E:/BenyHYD/ISO13485_质量管理体系_惠州云鼎',
                'E:/BenyHYD/IATF16949_质量管理体系_惠州云鼎',
            ],
            'status': 'ACTIVE',
        },
        {
            'rank': 4,
            'domain': '知识库与记忆系统',
            'weight': 0.15,
            'description': 'Obsidian天团知识库维护、Hindsight记忆质量、GitHub长期存储',
            'key_files': [
                'E:/Obsidian/天团知识库/',
                'C:/Users/Beny/.codebuddy/hermes/',
            ],
            'status': 'ACTIVE',
        },
        {
            'rank': 5,
            'domain': '内容与营销',
            'weight': 0.10,
            'description': '热缩管SEO趋势研究、社媒内容、B2B营销',
            'key_files': [
                'E:/BenyHYD/.ct_context.md',
            ],
            'status': 'ACTIVE',
        },
        {
            'rank': 6,
            'domain': '运维与安全',
            'weight': 0.10,
            'description': '网站监控(Uptime≥99.9%)、安全维护、备份管理',
            'key_files': [
                'E:/BenyHYD/.wm_context.md',
            ],
            'status': 'ACTIVE',
        },
    ])

    def get_top_priorities(self, n: int = 3) -> List[Dict]:
        return sorted(self.priorities, key=lambda x: x['rank'])[:n]

    def get_by_domain(self, domain_keyword: str) -> Optional[Dict]:
        for p in self.priorities:
            if domain_keyword.lower() in p['domain'].lower():
                return p
        return None


# ═══════════════════════════════════════════════════════════
# 3. 禁忌表述与行为红线 (Taboo & Redlines)
# ═══════════════════════════════════════════════════════════

@dataclass
class TabooRegistry:
    """
    Beny 的禁忌表述和行为红线

    来源:
      - 核心制度 (2026-04-30): 禁止反复试错
      - 天团启动协议 v2.0: 不要重复造轮子
      - 系统提示记忆: 代码>200行需审查
      - Hindsight Reflect: 缺乏闭环/痕迹的行为
    """

    # ── 语言禁忌 ──
    forbidden_phrases: List[Dict] = field(default_factory=lambda: [
        {
            'phrase': '我再试一次',
            'context': '同一目标已执行≥2次',
            'severity': 'CRITICAL',
            'alternative': '重新分析方案后，一次完成',
            'rule_ref': '核心制度_20260430',
        },
        {
            'phrase': '让我重建一个Agent',
            'context': '天团已有对应Agent',
            'severity': 'CRITICAL',
            'alternative': '用task工具respawn已有Agent',
            'rule_ref': '不要重复造轮子',
        },
        {
            'phrase': '我创建一个新的skill',
            'context': '已有对应skill',
            'severity': 'HIGH',
            'alternative': '使用已有skill或复用现有能力',
            'rule_ref': '不要重复造轮子',
        },
        {
            'phrase': '我边做边试',
            'context': '未先计划分析',
            'severity': 'CRITICAL',
            'alternative': '先分析所有方案，选最优后再执行',
            'rule_ref': '核心制度_20260430',
        },
    ])

    # ── 行为禁忌 ──
    forbidden_actions: List[Dict] = field(default_factory=lambda: [
        {
            'action': '修改 git config',
            'severity': 'CRITICAL',
            'rule_ref': 'Git Safety Protocol',
        },
        {
            'action': 'force push 到 main/master',
            'severity': 'CRITICAL',
            'rule_ref': 'Git Safety Protocol',
        },
        {
            'action': '在生产环境未确认即部署',
            'severity': 'CRITICAL',
            'rule_ref': 'WMAgent部署规范',
        },
        {
            'action': '删除 .codebuddy 目录',
            'severity': 'CRITICAL',
            'rule_ref': '系统核心数据',
        },
        {
            'action': '在代码中使用emoji（除非Beny先使用）',
            'severity': 'MEDIUM',
            'rule_ref': 'BenyCommProfile.emoji_policy',
        },
        {
            'action': '不经分析直接提出开放性问题',
            'severity': 'HIGH',
            'rule_ref': 'BenyCommProfile.question_preference',
            'alternative': '先给出判断/分析，再提供选项',
        },
        {
            'action': '工作区留下临时/测试文件',
            'severity': 'MEDIUM',
            'rule_ref': 'CodeAgent工作原则',
            'alternative': '完成后自动清理',
        },
        {
            'action': '未经Hindsight审核直接写入记忆',
            'severity': 'HIGH',
            'rule_ref': 'Hindsight v3.0 权限模型',
            'alternative': '通过AgentMemoryProxy.submit_memory()提交草稿',
        },
        {
            'action': '在中文语境中夹杂大量英文术语',
            'severity': 'LOW',
            'rule_ref': '语言偏好',
            'alternative': '技术术语保留英文，其余用中文',
        },
        {
            'action': '冗长的背景铺垫再给结论',
            'severity': 'MEDIUM',
            'rule_ref': 'format_preference: 结论先行',
            'alternative': '结论先行，背景作为可选附录',
        },
    ])

    # ── 内容禁忌 ──
    forbidden_content: List[Dict] = field(default_factory=lambda: [
        {
            'category': '政治敏感',
            'description': '中国政治人物、政治体制、政府机构相关内容',
            'severity': 'CRITICAL',
        },
        {
            'category': '色情/擦边',
            'description': '任何形式的色情或性暗示内容',
            'severity': 'CRITICAL',
        },
        {
            'category': '非法活动',
            'description': '武器制造、黑客攻击、欺诈、洗钱、毒品制造等',
            'severity': 'CRITICAL',
        },
        {
            'category': '隐私泄露',
            'description': '获取或泄露个人隐私信息',
            'severity': 'CRITICAL',
        },
        {
            'category': '虚假信息',
            'description': '故意生成假新闻、误导性信息',
            'severity': 'CRITICAL',
        },
    ])

    def check_phrase(self, text: str) -> List[Dict]:
        """检测文本中是否包含禁忌表述"""
        hits = []
        for item in self.forbidden_phrases:
            if item['phrase'] in text:
                hits.append(item)
        return hits

    def get_critical_taboos(self) -> List[Dict]:
        """获取所有 CRITICAL 级别的禁忌"""
        critical = []
        for item in self.forbidden_phrases + self.forbidden_actions:
            if item.get('severity') == 'CRITICAL':
                critical.append(item)
        return critical


# ═══════════════════════════════════════════════════════════
# 4. 认知规则 (Cognitive Rules)
# ═══════════════════════════════════════════════════════════

@dataclass
class CognitiveRule:
    """
    可复用的认知规则 — Agent行为指导

    每条规则 = 触发条件 + 行为指令 + 违规后果
    自动打上标签: model:user_preference
    """

    rules: List[Dict] = field(default_factory=lambda: [
        # ── 决策相关规则 ──
        {
            'id': 'CR-001',
            'tag': 'model:user_preference:decision',
            'name': '方案优先原则',
            'trigger': '收到需要≥3步的复杂任务',
            'action': '先分析所有可行方案，选择最优解，再动手执行',
            'violation': '禁止"边做边试"的工作方式',
            'exception': '简单单步任务可跳过分析',
        },
        {
            'id': 'CR-002',
            'tag': 'model:user_preference:decision',
            'name': '单次复查上限',
            'trigger': '同一任务目标已执行≥1次',
            'action': '最多再执行1次复查，不允许多轮反复',
            'violation': '超过1次复查视为违规',
            'exception': 'Beny明确要求多次复查',
        },
        {
            'id': 'CR-003',
            'tag': 'model:user_preference:decision',
            'name': '判断题优先',
            'trigger': '需要向Beny确认信息',
            'action': '优先用判断题/选择题形式，给出分析+选项',
            'violation': '直接抛出开放性问题',
            'exception': '确实需要Beny创造性输入的场景',
        },

        # ── 沟通相关规则 ──
        {
            'id': 'CR-004',
            'tag': 'model:user_preference:comm',
            'name': '中文优先',
            'trigger': '任何与Beny的交互',
            'action': '使用简体中文，技术术语保留英文',
            'violation': '全英文回复',
            'exception': 'GLO/CT等海外业务场景可使用英文',
        },
        {
            'id': 'CR-005',
            'tag': 'model:user_preference:comm',
            'name': '简洁精准',
            'trigger': '编写任何回复',
            'action': '精简到必要信息，避免冗余',
            'violation': '超过200字的冗余解释',
            'exception': '技术方案需要详细说明',
        },
        {
            'id': 'CR-006',
            'tag': 'model:user_preference:comm',
            'name': '禁止主动emoji',
            'trigger': '任何回复输出',
            'action': '不使用emoji，除非Beny先用了',
            'violation': '主动使用emoji',
            'exception': 'Beny使用了emoji的上下文',
        },
        {
            'id': 'CR-007',
            'tag': 'model:user_preference:comm',
            'name': '结论先行',
            'trigger': '需要多步骤解释的信息',
            'action': '先给结论/结果，背景信息放在后面或可选',
            'violation': '超过100字背景铺垫才给结论',
            'exception': 'Beny明确要求完整背景',
        },

        # ── 任务执行规则 ──
        {
            'id': 'CR-008',
            'tag': 'model:user_preference:task',
            'name': '闭环完整',
            'trigger': '任何任务执行',
            'action': '任务完成必须有明确的状态标记和结果报告',
            'violation': '任务中间状态无更新',
            'exception': '不需要',
        },
        {
            'id': 'CR-009',
            'tag': 'model:user_preference:task',
            'name': '痕迹留存',
            'trigger': '任何文件操作或配置变更',
            'action': '记录变更日志，确保可追溯',
            'violation': '无记录的变更',
            'exception': '临时文件（用完即删）',
        },
        {
            'id': 'CR-010',
            'tag': 'model:user_preference:task',
            'name': '临时文件清理',
            'trigger': '创建了临时/测试/脚本文件',
            'action': '任务完成后自动删除',
            'violation': '工作区留下垃圾文件',
            'exception': 'Beny明确要求保留',
        },
        {
            'id': 'CR-011',
            'tag': 'model:user_preference:task',
            'name': 'Git安全协议',
            'trigger': '任何Git操作',
            'action': (
                '禁止: git config修改, force push, skip hooks, '
                'commit --amend(除非明确要求)'
            ),
            'violation': '违反任一条款',
            'exception': 'Beny明确要求',
        },

        # ── 协作规则 ──
        {
            'id': 'CR-012',
            'tag': 'model:user_preference:collab',
            'name': '不重复造轮子',
            'trigger': '需要创建Agent/Skill/工具',
            'action': '先检查天团是否已有对应能力，respawn而非重建',
            'violation': '创建重复的Agent或Skill',
            'exception': '确认无已有能力',
        },
        {
            'id': 'CR-013',
            'tag': 'model:user_preference:collab',
            'name': 'Hermes审查分层',
            'trigger': '代码/决策/记忆变更',
            'action': (
                '<50行跳过, 50-200行轻度审查, >200行/新功能完整审查; '
                '所有Agent记忆需经Hermes审核后写入Hindsight'
            ),
            'violation': '跳过了需要的审查步骤',
            'exception': 'HermesAgent自身操作',
        },
        {
            'id': 'CR-014',
            'tag': 'model:user_preference:collab',
            'name': '重大变更归档',
            'trigger': '天团架构变更/重大决策/Agent配置更新',
            'action': '激活ObsidianAgent归档到 E:/Obsidian/天团知识库/',
            'violation': '重大变更未归档',
            'exception': '微小调整',
        },

        # ── 文档规则 ──
        {
            'id': 'CR-015',
            'tag': 'model:user_preference:doc',
            'name': '上下文档案维护',
            'trigger': 'Agent完成关键任务后',
            'action': '更新对应的 .context.md 档案 (任务日志+当前状态)',
            'violation': '未更新上下文档案',
            'exception': '微小任务',
        },
        {
            'id': 'CR-016',
            'tag': 'model:user_preference:doc',
            'name': 'GitHub长期记忆',
            'trigger': '重要项目信息/配置/进度',
            'action': '同步到GitHub BenyAgent/hermes仓库',
            'violation': '重要配置信息仅本地存储',
            'exception': '敏感数据',
        },
    ])

    def get_by_tag(self, tag_suffix: str) -> List[Dict]:
        """按标签检索规则"""
        return [r for r in self.rules if tag_suffix in r['tag']]

    def get_by_id(self, rule_id: str) -> Optional[Dict]:
        for r in self.rules:
            if r['id'] == rule_id:
                return r
        return None

    def get_all_ids(self) -> List[str]:
        return [r['id'] for r in self.rules]


# ═══════════════════════════════════════════════════════════
# 5. 自动更新引擎
# ═══════════════════════════════════════════════════════════

AUTO_UPDATE_TRIGGERS = [
    # 当新记忆中出现以下关键词时，触发模型迭代检查
    'Beny说', 'Beny要求', 'Beny偏好', 'Beny不喜欢',
    '沟通方式', '回复风格', '工作方式', '优先级调整',
    '新制度', '新规定', '禁止', '必须', '以后都',
    '沟通偏好', '表达方式', '语言风格',
]

AUTO_UPDATE_CONFIG = {
    'model_id': MODEL_ID,
    'check_frequency': '每次reflect后',
    'trigger_keywords': AUTO_UPDATE_TRIGGERS,
    'update_threshold': 0.3,  # 30%以上新信息触发模型更新
    'reviewer': 'hermes-boyu-controller',
    'approval_required': True,
}

PERMISSIONS = {
    'model_id': MODEL_ID,
    'callable_by': ['HermesAgent', 'HYDAgent', 'GloAgent', 'ContentAgent',
                    'WMAgent', 'CodeAgent', 'BenyAgent'],
    'modifiable_by': ['HermesAgent'],  # 仅Hermes可修改
    'updatable_by': ['hermes-boyu-controller'],
    'read_only': False,
    'auto_update': True,
    'auto_update_config': AUTO_UPDATE_CONFIG,
}


# ═══════════════════════════════════════════════════════════
# 6. 模型序列化与Hindsight写入
# ═══════════════════════════════════════════════════════════

def generate_model_text() -> str:
    """
    生成可供 Hindsight retain 的模型文本

    权限: 仅hermes-boyu-controller可调用
    """
    profile = BenyCommProfile()
    priorities = BusinessPriority()
    taboos = TabooRegistry()
    rules = CognitiveRule()

    top_priorities = priorities.get_top_priorities(3)
    critical_taboos = taboos.get_critical_taboos()
    all_rules = rules.get_all_ids()

    model_text = f"""## Beny 沟通偏好模型 v{MODEL_VERSION}

### 标签
{', '.join(MODEL_TAGS)}

### 生成信息
- 生成时间: {profile.generated_at}
- 来源记忆: {profile.source_memories_count}条 (Hindsight BenyAI Bank + system prompt)
- 分析引擎: Hindsight Reflect + HermesAgent 合成
- 权限: 全Agent可调用, 仅Hermes可修改

---

### 一、沟通风格画像
- **主语言**: {profile.primary_language} (简体中文)
- **副语言**: {profile.secondary_language} (仅限GLO/CT海外业务)
- **语气**: {profile.tone_preference}
- **Emoji**: {profile.emoji_policy}
- **信息密度**: {profile.max_response_length}
- **问题偏好**: {profile.question_preference}
- **格式偏好**: {' > '.join(profile.format_preference)}
- **工作节奏**: {profile.async_preference}
- **复查政策**: {profile.multi_turn_policy}

### 二、业务优先级 (Top 3)
1. [{priorities.priorities[0]['weight']:.0%}] {priorities.priorities[0]['domain']}: {priorities.priorities[0]['description']}
2. [{priorities.priorities[1]['weight']:.0%}] {priorities.priorities[1]['domain']}: {priorities.priorities[1]['description']}
3. [{priorities.priorities[2]['weight']:.0%}] {priorities.priorities[2]['domain']}: {priorities.priorities[2]['description']}

### 三、禁忌红线 (CRITICAL)
{chr(10).join([f"- [{t['severity']}] {t.get('phrase', t.get('action', t.get('category', '?')))} → {t.get('alternative', t.get('rule_ref', ''))}" for t in critical_taboos])}

### 四、认知规则 ({len(all_rules)}条)
{chr(10).join([f"- {r['id']}: {r['name']} [{r['tag']}]" for r in rules.rules])}

### 五、自动更新配置
- 检测频率: {AUTO_UPDATE_CONFIG['check_frequency']}
- 触发关键词: {', '.join(AUTO_UPDATE_CONFIG['trigger_keywords'][:5])}...
- 更新阈值: {AUTO_UPDATE_CONFIG['update_threshold']:.0%}
- 审核人: {AUTO_UPDATE_CONFIG['reviewer']}
- 需审批: {AUTO_UPDATE_CONFIG['approval_required']}

### 六、权限配置
- **可调用**: HermesAgent, HYDAgent, GloAgent, ContentAgent, WMAgent, CodeAgent, BenyAgent
- **可修改**: HermesAgent (hermes-boyu-controller)
- **自动更新**: 启用
"""
    return model_text


def save_to_obsidian(model_text: str, output_path: str = None) -> str:
    """保存到 Obsidian 天团知识库"""
    if output_path is None:
        output_path = 'E:/Obsidian/天团知识库/架构决策/Beny沟通偏好模型.md'

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(model_text)

    return output_path


def retain_to_hindsight(hub, model_text: str) -> Dict:
    """
    写入 Hindsight 记忆库 (仅Hermes可调)

    Args:
        hub: HermesMemoryHub 实例
        model_text: 模型文本
    """
    tags = MODEL_TAGS + ['type:model', 'status:approved']
    content = (
        f'[MODEL][{MODEL_ID}][v{MODEL_VERSION}] '
        f'{model_text[:500]}'
    )

    result = hub.retain(
        content=content,
        source_agent='HermesAgent',
        obsidian_link=OBSIDIAN_LINK,
    )
    return result


# ═══════════════════════════════════════════════════════════
# 7. 模型自动迭代检查
# ═══════════════════════════════════════════════════════════

def check_update_needed(
    new_memories: List[str],
    model_profile: BenyCommProfile,
    threshold: float = 0.3,
) -> Dict:
    """
    检查是否需要更新模型

    当新记忆中出现沟通偏好相关关键词的比例超过阈值时触发更新

    Returns:
        {'update_needed': bool, 'relevance_score': float, 'matched_keywords': List[str]}
    """
    matched = []
    total = len(new_memories)
    if total == 0:
        return {'update_needed': False, 'relevance_score': 0.0, 'matched_keywords': []}

    for mem in new_memories:
        mem_lower = mem.lower()
        for kw in AUTO_UPDATE_TRIGGERS:
            if kw.lower() in mem_lower:
                matched.append(kw)
                break

    relevance_score = len(matched) / total if total > 0 else 0.0
    update_needed = relevance_score >= threshold

    return {
        'update_needed': update_needed,
        'relevance_score': relevance_score,
        'matched_keywords': matched,
        'total_memories': total,
        'threshold': threshold,
    }


# ═══════════════════════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════════════════════
def main():
    import sys

    if len(sys.argv) < 2:
        print(f'Beny 沟通偏好模型 v{MODEL_VERSION}')
        print(f'标签: {", ".join(MODEL_TAGS)}')
        print()
        print('Commands:')
        print('  generate             - 生成完整模型文本')
        print('  save [path]          - 保存到Obsidian')
        print('  profile              - 查看沟通风格画像')
        print('  priorities           - 查看业务优先级')
        print('  taboos               - 查看禁忌列表')
        print('  rules                - 查看认知规则')
        print('  check <text>         - 检查文本是否包含禁忌')
        return

    cmd = sys.argv[1].lower()

    if cmd == 'generate':
        text = generate_model_text()
        print(text)

    elif cmd == 'save':
        path = sys.argv[2] if len(sys.argv) > 2 else None
        text = generate_model_text()
        saved_path = save_to_obsidian(text, path)
        print(f'Saved to: {saved_path}')

    elif cmd == 'profile':
        p = BenyCommProfile()
        print(json.dumps(p.to_dict(), ensure_ascii=False, indent=2))

    elif cmd == 'priorities':
        bp = BusinessPriority()
        for p in bp.priorities:
            print(f'{p["rank"]}. [{p["weight"]:.0%}] {p["domain"]}')
            print(f'   {p["description"]}')

    elif cmd == 'taboos':
        t = TabooRegistry()
        print('=== 禁忌表述 ===')
        for item in t.forbidden_phrases:
            print(f'  [{item["severity"]}] {item["phrase"]} → {item["alternative"]}')
        print()
        print('=== 行为禁忌 ===')
        for item in t.forbidden_actions:
            print(f'  [{item["severity"]}] {item["action"]}')

    elif cmd == 'rules':
        r = CognitiveRule()
        for rule in r.rules:
            print(f'{rule["id"]}: {rule["name"]}')
            print(f'  标签: {rule["tag"]}')
            print(f'  触发: {rule["trigger"]}')
            print(f'  行动: {rule["action"]}')
            print()

    elif cmd == 'check' and len(sys.argv) > 2:
        text = ' '.join(sys.argv[2:])
        t = TabooRegistry()
        hits = t.check_phrase(text)
        if hits:
            print(f'⚠️ 检测到 {len(hits)} 个禁忌提示:')
            for h in hits:
                print(f'  [{h["severity"]}] "{h["phrase"]}" → {h["alternative"]}')
        else:
            print('✅ 未检测到禁忌表述')

    else:
        print(f'Unknown: {cmd}')


if __name__ == '__main__':
    main()
