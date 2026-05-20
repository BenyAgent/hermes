"""
天团v3.2 重生Zip自动更新引擎
@OB执行 / @HM调度 / 随宪章§9自动触发
用法: python tiantuan_rebirth_zip.py [update|status|history]
"""
import zipfile, json, hashlib, shutil, os, datetime
from pathlib import Path

HOME = Path(os.path.expanduser('~'))
OBSIDIAN_BASE = Path('E:/Obsidian/天团知识库')
OBSIDIAN_TIANTUAN = OBSIDIAN_BASE / '天团'
ARCHIVE_DIR = OBSIDIAN_TIANTUAN / '重生包历史'
BACKUP_DIR = Path('E:/BenyHYD') / '重生包备份'
ZIP_NAME = '天团v3.2终极重生包'
MAX_HISTORY = 3
MAX_AGE_DAYS = 30

def get_files():
    """收集所有重生依赖文件"""
    files = []
    # 核心宪法与档案
    for fname in ['TIANTUAN_CHARTER.md', 'TIANTUAN_REBIRTH.md']:
        f = HOME / '.codebuddy/hermes' / fname
        if f.exists(): files.append((f, f'hermes/{fname}'))
    # 协议
    p = Path('C:/Users/Beny/CodeBuddy/20260430112424/.tiantuan_protocol.md')
    if p.exists(): files.append((p, 'hermes/.tiantuan_protocol.md'))
    # 模型
    m = HOME / '.codebuddy/models.json'
    if m.exists(): files.append((m, 'models.json'))
    # Agent上下文
    for a in ['hermes','code','blu','hyd','glo','ct','wm','obsidian']:
        f = Path(f'E:/BenyHYD/.{a}_context.md')
        if f.exists(): files.append((f, f'context/.{a}_context.md'))
    # Obsidian架构决策(最新)
    arch = OBSIDIAN_BASE / '架构决策'
    if arch.exists():
        for f in sorted(arch.glob('2026-05-19-*.md')):
            files.append((f, f'decisions/{f.name}'))
    # Agent清单
    al = OBSIDIAN_TIANTUAN / 'Agent清单.md'
    if al.exists(): files.append((al, 'decisions/Agent清单.md'))
    return files

def checksum(filepath):
    return hashlib.sha256(filepath.read_bytes()).hexdigest()[:16]

def update():
    files = get_files()
    timestamp = datetime.datetime.now()
    version = timestamp.strftime('%Y%m%d_%H%M')
    zip_path = OBSIDIAN_TIANTUAN / f'{ZIP_NAME}_{version}.zip'
    main_zip = OBSIDIAN_TIANTUAN / f'{ZIP_NAME}_20260519.zip'

    # Step 1: 备份旧版
    ARCHIVE_DIR.mkdir(parents=True, exist_ok=True)
    if main_zip.exists():
        old = ARCHIVE_DIR / f'{ZIP_NAME}_{timestamp.strftime("%Y%m%d_%H%M%S")}.zip'
        shutil.copy(main_zip, old)
        # 清理超过3个历史版本
        archives = sorted(ARCHIVE_DIR.glob(f'{ZIP_NAME}_*.zip'))
        for a in archives[:-MAX_HISTORY]:
            a.unlink()
        # 清理超过30天的
        cutoff = timestamp - datetime.timedelta(days=MAX_AGE_DAYS)
        for a in archives:
            if datetime.datetime.fromtimestamp(a.stat().st_mtime) < cutoff:
                a.unlink()

    # Step 2: 生成新ZIP
    with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
        for src, arc in files:
            if src.exists():
                z.write(src, arc)

    # Step 3: 校验和
    chk = checksum(zip_path)

    # Step 4: 覆盖主包
    shutil.copy(zip_path, main_zip)
    zip_path.unlink()

    # Step 5: 多副本备份
    BACKUP_DIR.mkdir(parents=True, exist_ok=True)
    shutil.copy(main_zip, BACKUP_DIR / main_zip.name)

    # Step 6: 日志
    log_file = OBSIDIAN_TIANTUAN / '重生包更新日志.md'
    log_entry = f"\n| {timestamp.strftime('%Y-%m-%d %H:%M')} | v{version} | {main_zip.stat().st_size/1024:.0f}KB | {len(files)}文件 | SHA256:{chk} |"
    with open(log_file, 'a', encoding='utf-8') as lf:
        if not log_file.exists() or log_file.stat().st_size == 0:
            lf.write('# 重生包更新日志\n\n| 时间 | 版本 | 大小 | 文件数 | 校验和 |\n|------|------|------|--------|--------|')
        lf.write(log_entry)

    return {'version': version, 'size': main_zip.stat().st_size, 'files': len(files), 'checksum': chk, 'time': timestamp.isoformat()}

def status():
    main_zip = OBSIDIAN_TIANTUAN / f'{ZIP_NAME}_20260519.zip'
    if not main_zip.exists():
        return {'error': '主重生包不存在'}
    archives = sorted(ARCHIVE_DIR.glob(f'{ZIP_NAME}_*.zip')) if ARCHIVE_DIR.exists() else []
    return {
        'main': {'name': main_zip.name, 'size': f'{main_zip.stat().st_size/1024:.0f}KB', 'mtime': datetime.datetime.fromtimestamp(main_zip.stat().st_mtime).isoformat()},
        'history': [{'name': a.name, 'mtime': datetime.datetime.fromtimestamp(a.stat().st_mtime).isoformat()} for a in archives],
        'backup_dir': str(BACKUP_DIR) if BACKUP_DIR.exists() else 'NOT FOUND'
    }

if __name__ == '__main__':
    import sys
    cmd = sys.argv[1] if len(sys.argv) > 1 else 'status'
    if cmd == 'update':
        result = update()
        print(f'UPDATED: v{result["version"]} | {result["size"]/1024:.0f}KB | {result["files"]} files | SHA256:{result["checksum"]}')
    elif cmd == 'status':
        print(json.dumps(status(), ensure_ascii=False, indent=2))
    else:
        print('Usage: python tiantuan_rebirth_zip.py [update|status]')
