"""
Approval Gate v1.0 — MCP全局自治审批网关
=========================================
拦截危险操作，需要确认码/审批才能执行
支持：远程审批 + 本地审批 + 审批日志

用法：
  from approval_gate import ApprovalGate
  
  gate = ApprovalGate()
  
  # 注册危险操作
  gate.register_operation('delete_db', '删除生产数据库', severity='critical')
  
  # 执行前审批
  if gate.request_approval('delete_db', requester='CodeAgent'):
      execute_dangerous_operation()
  
  # 查看审批日志
  gate.show_log()
"""

import json
import os
import hashlib
import secrets
import time
from datetime import datetime, timezone
from dataclasses import dataclass, field
from typing import Dict, List, Optional
from enum import Enum


class Severity(Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class ApprovalStatus(Enum):
    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    EXPIRED = "expired"


@dataclass
class ApprovalRequest:
    """审批请求"""
    request_id: str
    operation: str
    description: str
    requester: str
    severity: Severity
    status: ApprovalStatus = ApprovalStatus.PENDING
    confirmation_code: str = ""
    created_at: str = ""
    resolved_at: str = ""
    notes: str = ""

    def __post_init__(self):
        if not self.created_at:
            self.created_at = datetime.now(timezone.utc).isoformat()
        if not self.confirmation_code:
            self.confirmation_code = secrets.token_hex(4).upper()


class ApprovalGate:
    """
    审批网关 — 天团全局操作安全阀
    
    工作流程:
    1. 注册危险操作 (register_operation)
    2. 执行前请求审批 (request_approval)
    3. 审批通过/拒绝 (approve / reject)
    4. 记录审批日志 (自动)
    """

    def __init__(self, storage_dir: str = None):
        if storage_dir is None:
            storage_dir = os.path.expanduser(r'~\.codebuddy\hermes')
        
        self.storage_dir = storage_dir
        os.makedirs(storage_dir, exist_ok=True)
        
        self.log_file = os.path.join(storage_dir, 'approval_log.jsonl')
        self.config_file = os.path.join(storage_dir, 'approval_config.json')
        
        # 注册的危险操作
        self.operations: Dict[str, dict] = {}
        
        # 待审批队列
        self.pending: Dict[str, ApprovalRequest] = {}
        
        # 加载配置
        self._load_config()
        self._register_default_operations()

    def _load_config(self):
        """加载审批配置"""
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r', encoding='utf-8') as f:
                config = json.load(f)
                for op_id, op_info in config.get('operations', {}).items():
                    self.operations[op_id] = op_info

    def _save_config(self):
        """保存审批配置"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump({
                'operations': self.operations,
                'version': '1.0',
                'updated_at': datetime.now(timezone.utc).isoformat(),
            }, f, ensure_ascii=False, indent=2)

    def _register_default_operations(self):
        """注册默认危险操作"""
        defaults = {
            'delete_db': {
                'description': '删除数据库/数据表',
                'severity': 'critical',
                'requires_confirmation': True,
                'auto_expire_minutes': 5,
            },
            'drop_production_data': {
                'description': '删除生产环境数据',
                'severity': 'critical',
                'requires_confirmation': True,
                'auto_expire_minutes': 5,
            },
            'modify_system_config': {
                'description': '修改系统核心配置',
                'severity': 'high',
                'requires_confirmation': True,
                'auto_expire_minutes': 15,
            },
            'deploy_production': {
                'description': '部署到生产环境',
                'severity': 'high',
                'requires_confirmation': True,
                'auto_expire_minutes': 10,
            },
            'modify_memory_bank': {
                'description': '修改Hindsight记忆库',
                'severity': 'medium',
                'requires_confirmation': False,
                'auto_expire_minutes': 30,
            },
            'execute_shell_command': {
                'description': '执行Shell命令',
                'severity': 'medium',
                'requires_confirmation': False,
                'auto_expire_minutes': 15,
            },
        }
        for op_id, info in defaults.items():
            if op_id not in self.operations:
                self.operations[op_id] = info
        self._save_config()

    def register_operation(
        self,
        operation_id: str,
        description: str,
        severity: str = 'medium',
        requires_confirmation: bool = True,
        auto_expire_minutes: int = 10,
    ):
        """注册一个需要审批的危险操作"""
        self.operations[operation_id] = {
            'description': description,
            'severity': severity,
            'requires_confirmation': requires_confirmation,
            'auto_expire_minutes': auto_expire_minutes,
        }
        self._save_config()
        return f"✅ 已注册危险操作: {operation_id} ({description})"

    def request_approval(
        self,
        operation: str,
        requester: str = 'CodeAgent',
        notes: str = '',
    ) -> dict:
        """
        请求审批 — 在执行危险操作前调用
        
        Returns:
            {'approved': bool, 'request_id': str, 'message': str, 'confirmation_code': str}
        """
        op_info = self.operations.get(operation)
        
        if not op_info:
            return {
                'approved': True,  # 未注册的操作默认允许
                'request_id': '',
                'message': f'⚠️ 未注册操作"{operation}"，默认放行',
            }
        
        severity = Severity(op_info['severity'])
        
        # 低风险操作自动放行
        if severity == Severity.LOW:
            self._log(operation, requester, 'auto_approved', notes)
            return {
                'approved': True,
                'request_id': '',
                'message': f'✅ 低风险操作"{operation}"自动放行',
            }
        
        # 创建审批请求
        req = ApprovalRequest(
            request_id=f"APR-{int(time.time())}-{secrets.token_hex(3)}",
            operation=operation,
            description=op_info['description'],
            requester=requester,
            severity=severity,
            notes=notes,
        )
        self.pending[req.request_id] = req
        
        # 记录日志
        self._log(operation, requester, 'pending', notes, req.request_id)
        
        # 检查是否需要确认码
        if op_info.get('requires_confirmation', False):
            return {
                'approved': False,
                'request_id': req.request_id,
                'confirmation_code': req.confirmation_code,
                'message': (
                    f'🔒 危险操作"{op_info["description"]}"需要审批！\n'
                    f'   请求ID: {req.request_id}\n'
                    f'   确认码: {req.confirmation_code}\n'
                    f'   请使用 approve("{req.confirmation_code}") 确认执行'
                ),
            }
        
        # 不需要确认码，记录待审批
        return {
            'approved': False,
            'request_id': req.request_id,
            'confirmation_code': '',
            'message': (
                f'⏳ 操作"{op_info["description"]}"需要审批\n'
                f'   请求ID: {req.request_id}\n'
                f'   请在1分钟内确认'
            ),
        }

    def approve(self, confirmation_code: str) -> dict:
        """审批通过"""
        for req_id, req in self.pending.items():
            if req.confirmation_code == confirmation_code:
                req.status = ApprovalStatus.APPROVED
                req.resolved_at = datetime.now(timezone.utc).isoformat()
                self._log(req.operation, req.requester, 'approved', req.notes, req_id)
                del self.pending[req_id]
                return {
                    'approved': True,
                    'message': f'✅ 已批准: {req.operation} ({req.description})',
                    'request_id': req_id,
                }
        return {'approved': False, 'message': '❌ 确认码无效或已过期'}

    def reject(self, confirmation_code: str) -> dict:
        """审批拒绝"""
        for req_id, req in list(self.pending.items()):
            if req.confirmation_code == confirmation_code:
                req.status = ApprovalStatus.REJECTED
                req.resolved_at = datetime.now(timezone.utc).isoformat()
                self._log(req.operation, req.requester, 'rejected', req.notes, req_id)
                del self.pending[req_id]
                return {
                    'approved': False,
                    'message': f'❌ 已拒绝: {req.operation}',
                    'request_id': req_id,
                }
        return {'approved': False, 'message': '确认码无效'}

    def check_operation(self, operation: str) -> dict:
        """检查操作是否需要审批"""
        op_info = self.operations.get(operation)
        if not op_info:
            return {'requires_approval': False, 'severity': 'none'}
        return {
            'requires_approval': True,
            'severity': op_info['severity'],
            'description': op_info['description'],
            'requires_confirmation': op_info.get('requires_confirmation', True),
        }

    def _log(self, operation: str, requester: str, status: str, notes: str, request_id: str = ''):
        """记录审批日志"""
        entry = {
            'timestamp': datetime.now(timezone.utc).isoformat(),
            'operation': operation,
            'requester': requester,
            'status': status,
            'request_id': request_id,
            'notes': notes,
        }
        with open(self.log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(entry, ensure_ascii=False) + '\n')

    def show_log(self, limit: int = 20) -> List[dict]:
        """显示审批日志"""
        if not os.path.exists(self.log_file):
            return []
        entries = []
        with open(self.log_file, 'r', encoding='utf-8') as f:
            for line in f.readlines()[-limit:]:
                if line.strip():
                    entries.append(json.loads(line.strip()))
        return entries

    def list_pending(self) -> List[dict]:
        """列出待审批请求"""
        return [{
            'request_id': r.request_id,
            'operation': r.operation,
            'description': r.description,
            'requester': r.requester,
            'severity': r.severity.value,
            'confirmation_code': r.confirmation_code if r.severity in (Severity.HIGH, Severity.CRITICAL) else '',
            'created_at': r.created_at,
        } for r in self.pending.values()]

    def status(self) -> dict:
        """审批网关状态"""
        log_count = 0
        if os.path.exists(self.log_file):
            with open(self.log_file, 'r', encoding='utf-8') as f:
                log_count = sum(1 for _ in f)
        return {
            'registered_operations': len(self.operations),
            'pending_approvals': len(self.pending),
            'total_logs': log_count,
            'storage_dir': self.storage_dir,
        }


# ═══════════════════════════════════════════
# CLI
# ═══════════════════════════════════════════
def main():
    import sys
    
    gate = ApprovalGate()
    
    if len(sys.argv) < 2:
        print('ApprovalGate v1.0 — MCP全局自治审批网关')
        print()
        print('命令:')
        print('  status                     - 查看审批网关状态')
        print('  list                       - 列出待审批请求')
        print('  check <operation>          - 检查操作是否需要审批')
        print('  request <op> [agent]       - 请求审批')
        print('  approve <code>             - 输入确认码审批')
        print('  reject <code>              - 拒绝审批')
        print('  log [limit]                - 查看审批日志')
        print('  demo                       - 演示完整审批流程')
        return
    
    cmd = sys.argv[1]
    
    if cmd == 'status':
        s = gate.status()
        print(f"审批网关状态:")
        print(f"  已注册操作: {s['registered_operations']}")
        print(f"  待审批: {s['pending_approvals']}")
        print(f"  日志总数: {s['total_logs']}")
    
    elif cmd == 'list':
        pending = gate.list_pending()
        if not pending:
            print('✅ 无待审批操作')
        for p in pending:
            print(f"  [{p['severity']}] {p['operation']} - {p['requester']}")
            if p['confirmation_code']:
                print(f"      确认码: {p['confirmation_code']}")
    
    elif cmd == 'check' and len(sys.argv) > 2:
        result = gate.check_operation(sys.argv[2])
        print(f"操作检查: {sys.argv[2]}")
        print(f"  需要审批: {result['requires_approval']}")
        print(f"  风险等级: {result.get('severity','none')}")
        if result.get('description'):
            print(f"  描述: {result['description']}")
    
    elif cmd == 'request' and len(sys.argv) > 2:
        op = sys.argv[2]
        agent = sys.argv[3] if len(sys.argv) > 3 else 'CodeAgent'
        result = gate.request_approval(op, requester=agent)
        print(result['message'])
    
    elif cmd == 'approve' and len(sys.argv) > 2:
        result = gate.approve(sys.argv[2])
        print(result['message'])
    
    elif cmd == 'reject' and len(sys.argv) > 2:
        result = gate.reject(sys.argv[2])
        print(result['message'])
    
    elif cmd == 'log':
        limit = int(sys.argv[2]) if len(sys.argv) > 2 else 20
        for entry in gate.show_log(limit):
            icon = '✅' if entry['status'] == 'approved' else '❌' if entry['status'] == 'rejected' else '⏳'
            print(f"  {icon} [{entry['timestamp'][:19]}] {entry['operation']} by {entry['requester']} → {entry['status']}")
    
    elif cmd == 'demo':
        print("=== 审批网关演示 ===\n")
        
        # 1. 检查操作
        print("1. 检查 delete_db 操作:")
        r = gate.check_operation('delete_db')
        print(f"   需要审批: {r['requires_approval']}, 风险: {r['severity']}")
        
        # 2. 请求审批
        print("\n2. 请求审批 delete_db:")
        r = gate.request_approval('delete_db', requester='CodeAgent', notes='清理测试数据库')
        print(f"   {r['message']}")
        
        # 3. 错误确认码
        print("\n3. 测试错误确认码:")
        r = gate.approve('WRONG-CODE')
        print(f"   {r['message']}")
        
        # 4. 查看待审批列表
        print("\n4. 待审批列表:")
        for p in gate.list_pending():
            print(f"   [{p['severity']}] {p['operation']} 确认码:{p['confirmation_code']}")
            # 保存确认码用于下一步
            code = p['confirmation_code']
        
        # 5. 正确审批
        print(f"\n5. 使用确认码 {code} 审批:")
        r = gate.approve(code)
        print(f"   {r['message']}")
        
        # 6. 日志
        print("\n6. 审批日志:")
        for e in gate.show_log(5):
            print(f"   [{e['timestamp'][:19]}] {e['operation']} → {e['status']}")
        
        print(f"\n演示完成 — 审批网关正常运行")


if __name__ == '__main__':
    main()
