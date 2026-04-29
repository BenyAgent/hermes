#!/usr/bin/env python3
"""
Hermes CLI - BenyAI 天团调度核心
多 Agent 协作框架，支持 Profile 隔离实例
"""

import argparse
import json
import os
import sys
from pathlib import Path

# 配置目录
CONFIG_DIR = Path.home() / ".hermes"
PROFILES_FILE = CONFIG_DIR / "profiles.json"
CURRENT_PROFILE_FILE = CONFIG_DIR / "current_profile.txt"


def ensure_config():
    """确保配置目录存在"""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if not PROFILES_FILE.exists():
        with open(PROFILES_FILE, "w", encoding="utf-8") as f:
            json.dump({}, f)


def load_profiles():
    """加载所有 Profile"""
    ensure_config()
    with open(PROFILES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_profiles(profiles):
    """保存所有 Profile"""
    ensure_config()
    with open(PROFILES_FILE, "w", encoding="utf-8") as f:
        json.dump(profiles, f, ensure_ascii=False, indent=2)


def get_current_profile():
    """获取当前 Profile"""
    if CURRENT_PROFILE_FILE.exists():
        with open(CURRENT_PROFILE_FILE, "r", encoding="utf-8") as f:
            return f.read().strip()
    return None


def set_current_profile(name):
    """设置当前 Profile"""
    with open(CURRENT_PROFILE_FILE, "w", encoding="utf-8") as f:
        f.write(name)


def cmd_profile_list(args):
    """列出所有 Profile"""
    profiles = load_profiles()
    current = get_current_profile()

    if not profiles:
        print("No profiles found. Create one with: hermes profile create <name>")
        return

    print(f"{'Name':<20} {'Description':<40} {'Active'}")
    print("-" * 70)
    for name, info in profiles.items():
        active = " ← current" if name == current else ""
        desc = info.get("description", "")[:38]
        print(f"{name:<20} {desc:<40} {active}")


def cmd_profile_create(args):
    """创建新 Profile"""
    profiles = load_profiles()

    if args.name in profiles:
        print(f"Profile '{args.name}' already exists.")
        return

    profiles[args.name] = {
        "description": args.description or "",
        "config": {},
        "created": str(Path.home())
    }
    save_profiles(profiles)
    print(f"Created profile: {args.name}")
    print(f"Switch to it with: hermes profile use {args.name}")


def cmd_profile_use(args):
    """切换当前 Profile"""
    profiles = load_profiles()

    if args.name not in profiles:
        print(f"Profile '{args.name}' not found.")
        return

    set_current_profile(args.name)
    print(f"Switched to profile: {args.name}")


def cmd_profile_current(args):
    """显示当前 Profile"""
    current = get_current_profile()

    if not current:
        print("No active profile.")
        return

    profiles = load_profiles()
    if current in profiles:
        info = profiles[current]
        print(f"Current profile: {current}")
        print(f"Description: {info.get('description', 'N/A')}")


def cmd_config_set(args):
    """设置配置项"""
    profiles = load_profiles()
    current = get_current_profile()

    if not current:
        print("No active profile. Run 'hermes profile use <name>' first.")
        return

    if current not in profiles:
        print(f"Profile '{current}' not found.")
        return

    profiles[current]["config"][args.key] = args.value
    save_profiles(profiles)
    print(f"Set {args.key} = {args.value} in profile '{current}'")


def cmd_config_get(args):
    """获取配置项"""
    profiles = load_profiles()
    current = get_current_profile()

    if not current:
        print("No active profile.")
        return

    if current not in profiles:
        print(f"Profile '{current}' not found.")
        return

    config = profiles[current].get("config", {})
    if args.key in config:
        print(f"{args.key} = {config[args.key]}")
    else:
        print(f"Key '{args.key}' not found in profile '{current}'")


def cmd_config_list(args):
    """列出所有配置"""
    profiles = load_profiles()
    current = get_current_profile()

    if not current or current not in profiles:
        print("No active profile.")
        return

    config = profiles[current].get("config", {})
    if not config:
        print(f"No configuration in profile '{current}'")
        return

    print(f"Configuration for '{current}':")
    for key, value in config.items():
        print(f"  {key} = {value}")


def main():
    parser = argparse.ArgumentParser(
        description="Hermes CLI - BenyAI 天团调度核心",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Profile commands
    profile_parser = subparsers.add_parser("profile", help="Profile management")
    profile_subparsers = profile_parser.add_subparsers(dest="profile_command")

    profile_list = profile_subparsers.add_parser("list", help="List all profiles")
    profile_list.set_defaults(func=cmd_profile_list)

    profile_create = profile_subparsers.add_parser("create", help="Create a new profile")
    profile_create.add_argument("name", help="Profile name")
    profile_create.add_argument("--description", "-d", help="Profile description")
    profile_create.set_defaults(func=cmd_profile_create)

    profile_use = profile_subparsers.add_parser("use", help="Switch to a profile")
    profile_use.add_argument("name", help="Profile name")
    profile_use.set_defaults(func=cmd_profile_use)

    profile_current = profile_subparsers.add_parser("current", help="Show current profile")
    profile_current.set_defaults(func=cmd_profile_current)

    # Config commands
    config_parser = subparsers.add_parser("config", help="Configuration management")
    config_subparsers = config_parser.add_subparsers(dest="config_command")

    config_set = config_subparsers.add_parser("set", help="Set a config value")
    config_set.add_argument("key", help="Config key")
    config_set.add_argument("value", help="Config value")
    config_set.set_defaults(func=cmd_config_set)

    config_get = config_subparsers.add_parser("get", help="Get a config value")
    config_get.add_argument("key", help="Config key")
    config_get.set_defaults(func=cmd_config_get)

    config_list = config_subparsers.add_parser("list", help="List all config")
    config_list.set_defaults(func=cmd_config_list)

    args = parser.parse_args()

    if args.command == "profile" and hasattr(args, "func"):
        args.func(args)
    elif args.command == "config" and hasattr(args, "func"):
        args.func(args)
    elif args.command == "profile" and args.profile_command is None:
        profile_parser.print_help()
    elif args.command == "config" and args.config_command is None:
        config_parser.print_help()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
