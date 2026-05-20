#!/usr/bin/env python3
"""
天团全真拟人浏览器引擎 v2.0
@Blu 专属 · Edge为主（Beny习惯）· Chrome+Ghelper为海外站点备援
用法:
    python tiantuan_browser.py browse <url>           # 拟人浏览抓取（自动判断Edge/Chrome）
    python tiantuan_browser.py scrape <url> --edge      # 强制Edge
    python tiantuan_browser.py scrape <url> --chrome    # 强制Chrome+Ghelper
"""

import asyncio, json, sys, time, random, os, shutil, tempfile
from pathlib import Path
from playwright.async_api import async_playwright

# ==================== 浏览器配置 ====================
# Edge (Beny主力浏览器·日常上网)
EDGE_USER_DATA = r"C:\Users\Beny\AppData\Local\Microsoft\Edge\User Data"
EDGE_EXE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"

# Chrome (海外站点备援·含Ghelper代理扩展)
CHROME_USER_DATA = r"C:\Users\Beny\AppData\Local\Google\Chrome\User Data"
CHROME_EXE = r"C:\Users\Beny\AppData\Local\Google\Chrome\Application\chrome.exe"
GHELPER_EXT_ID = "cieikaeocafmceoapfogpffaalkncpkc"

# 通用参数
VIEWPORT = {"width": 1440, "height": 900}
DEFAULT_TIMEOUT = 120000
SCROLL_PAUSE_MIN, SCROLL_PAUSE_MAX = 0.8, 2.5
SCROLL_DIST_MIN, SCROLL_DIST_MAX = 200, 500
PAGE_LOAD_WAIT = 3.0


class TiantuanBrowser:
    """天团拟人浏览器 - Edge优先，Chrome+Ghelper备援"""

    def __init__(self, browser="auto", headless=False):
        self.browser_choice = browser  # "auto" | "edge" | "chrome"
        self.headless = headless
        self.context = None
        self.page = None
        self._temp_dir = None
        self._actual_browser = None

    # ==================== 浏览器选择 ====================
    def _auto_select(self) -> str:
        """自动选择浏览器"""
        edge_running = self._is_browser_running("msedge")
        chrome_running = self._is_browser_running("chrome")

        if self.browser_choice == "edge":
            return "edge"
        if self.browser_choice == "chrome":
            return "chrome"

        # auto模式: Edge优先
        if not edge_running:
            return "edge"
        if not chrome_running:
            return "chrome"
        # 都在运行，用Edge（Edge支持多实例锁更松）
        return "edge"

    @staticmethod
    def _is_browser_running(proc_name: str) -> bool:
        try:
            import subprocess
            result = subprocess.run(
                ["tasklist", "/FI", f"IMAGENAME eq {proc_name}.exe"],
                capture_output=True, text=True
            )
            return proc_name in result.stdout
        except:
            return False

    # ==================== User Data 锁定处理 ====================
    def _is_user_data_locked(self, user_data_dir: str) -> bool:
        lock_file = os.path.join(user_data_dir, "SingletonLock")
        if os.path.exists(lock_file):
            try:
                with open(lock_file, 'r+'):
                    pass
                return False
            except (IOError, PermissionError):
                return True
        return False

    def _copy_user_data(self, src_dir: str) -> str:
        """复制用户数据到临时目录"""
        self._temp_dir = tempfile.mkdtemp(prefix="tiantuan_edge_")
        print(f"   [TEMP] Copying user data to: {self._temp_dir}")

        # Copy Default profile essentials
        default_src = os.path.join(src_dir, "Default")
        default_dst = os.path.join(self._temp_dir, "Default")
        os.makedirs(default_dst, exist_ok=True)

        for item in ["Extensions", "Local Storage", "Preferences",
                      "Secure Preferences", "Login Data", "Cookies"]:
            src = os.path.join(default_src, item)
            if os.path.exists(src):
                dst = os.path.join(default_dst, item)
                try:
                    if os.path.isdir(src):
                        shutil.copytree(src, dst, dirs_exist_ok=True)
                    else:
                        shutil.copy2(src, dst)
                except:
                    pass

        # Copy Local State
        src_state = os.path.join(src_dir, "Local State")
        if os.path.exists(src_state):
            shutil.copy2(src_state, os.path.join(self._temp_dir, "Local State"))

        return self._temp_dir

    # ==================== 启动 ====================
    async def start(self):
        browser_type = self._auto_select()
        self._actual_browser = browser_type

        if browser_type == "edge":
            exe, user_dir = EDGE_EXE, EDGE_USER_DATA
            label = "Edge (直连·Beny主力)"
        else:
            exe, user_dir = CHROME_EXE, CHROME_USER_DATA
            label = "Chrome (Ghelper代理·海外)"

        locked = self._is_user_data_locked(user_dir)
        if locked:
            print(f"   [LOCKED] {browser_type} user data locked, using temp copy")
            user_dir = self._copy_user_data(user_dir)
        else:
            print(f"   [OK] Reusing Beny {label}")

        p = await async_playwright().start()
        self.context = await p.chromium.launch_persistent_context(
            user_data_dir=user_dir,
            executable_path=exe,
            headless=self.headless,
            viewport=VIEWPORT,
            locale="zh-CN",
            timezone_id="Asia/Shanghai",
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                "--disable-dev-shm-usage",
            ],
        )

        pages = self.context.pages
        self.page = pages[0] if pages else await self.context.new_page()

        # 隐藏自动化标记
        await self.page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
        """)

        print(f"   [READY] Browser: {label}")
        return self

    async def stop(self):
        if self.context:
            await self.context.close()
        if self._temp_dir and os.path.exists(self._temp_dir):
            try:
                shutil.rmtree(self._temp_dir, ignore_errors=True)
            except:
                pass

    # ==================== 拟人浏览 ====================
    async def human_visit(self, url: str) -> dict:
        result = {"url": url, "browser": self._actual_browser, "title": "", "content": "", "images": []}

        print(f"\n  @Blu browsing: {url}")
        print(f"  Browser: {self._actual_browser}")

        await self.page.goto(url, wait_until="domcontentloaded", timeout=DEFAULT_TIMEOUT)
        await self._pause(PAGE_LOAD_WAIT)

        try:
            await self.page.wait_for_load_state("networkidle", timeout=30000)
        except:
            pass

        result["title"] = await self.page.title()
        print(f"  Page: {result['title']}")

        await self._human_scroll()

        result["content"] = await self._extract_text()
        result["images"] = await self._extract_images()
        result["final_url"] = self.page.url

        print(f"  Done: {len(result['content'])} chars, {len(result['images'])} images")
        return result

    async def _pause(self, base: float):
        await asyncio.sleep(base + random.uniform(0.3, 1.2))

    async def _human_scroll(self):
        total_height = await self.page.evaluate("document.body.scrollHeight")
        pos, count = 0, 0

        while pos < total_height - 300:
            dist = random.randint(SCROLL_DIST_MIN, SCROLL_DIST_MAX)
            pos += dist
            await self.page.evaluate(f"window.scrollTo({{top: {pos}, behavior: 'smooth'}})")
            await asyncio.sleep(random.uniform(SCROLL_PAUSE_MIN, SCROLL_PAUSE_MAX))

            if random.random() < 0.15:  # 偶尔回滚
                pos = max(0, pos - random.randint(30, 80))
                await self.page.evaluate(f"window.scrollTo({{top: {pos}, behavior: 'smooth'}})")
                await asyncio.sleep(0.5)

            count += 1
            total_height = await self.page.evaluate("document.body.scrollHeight")

        await self.page.evaluate("window.scrollTo({top: 0, behavior: 'smooth'})")
        await asyncio.sleep(1.0)

    async def _extract_text(self) -> str:
        return await self.page.evaluate("""
            () => {
                document.querySelectorAll('script,style,noscript,svg,iframe,nav,footer')
                    .forEach(el => el.remove());
                const main = document.querySelector('main,article,#content,.content')
                          || document.body;
                return main.innerText.replace(/\\n{3,}/g, '\\n\\n').trim();
            }
        """)

    async def _extract_images(self) -> list:
        images = await self.page.evaluate("""
            () => Array.from(document.querySelectorAll('img[src]'))
                .map(img => ({src: img.src, alt: img.alt || '',
                              w: img.naturalWidth || 0, h: img.naturalHeight || 0}))
                .filter(img => img.w > 100 && img.h > 100)
                .filter(img => !/(avatar|logo|icon|banner)/i.test(img.src))
        """)
        seen, unique = set(), []
        for img in images:
            if img["src"] not in seen:
                seen.add(img["src"])
                unique.append(img)
        return unique

    async def screenshot(self, filepath: str):
        await self.page.screenshot(path=filepath, full_page=True)
        print(f"  Screenshot: {filepath}")


# ==================== CLI ====================
async def main():
    if len(sys.argv) < 3:
        print(__doc__)
        print("Usage: python tiantuan_browser.py <browse|scrape|shot> <url> [--edge|--chrome] [--headless]")
        return

    cmd, url = sys.argv[1], sys.argv[2]
    browser = "auto"
    headless = "--headless" in sys.argv

    if "--edge" in sys.argv:
        browser = "edge"
    elif "--chrome" in sys.argv:
        browser = "chrome"

    tb = TiantuanBrowser(browser=browser, headless=headless)

    try:
        await tb.start()

        if cmd in ("browse", "scrape"):
            result = await tb.human_visit(url)
            if cmd == "browse":
                print("\n---JSON_START---")
                print(json.dumps(result, ensure_ascii=False, indent=2)[:10000])
                print("---JSON_END---")
            else:
                print(json.dumps(result, ensure_ascii=False))

        elif cmd == "shot":
            path = f"C:\\Users\\Beny\\Desktop\\screenshot_{int(time.time())}.png"
            await tb.screenshot(path)

    finally:
        await tb.stop()


if __name__ == "__main__":
    asyncio.run(main())
