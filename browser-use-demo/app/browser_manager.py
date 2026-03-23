from typing import Dict, Optional
from browser_use_demo.tools import BrowserTool
import asyncio

class BrowserManager:
    """浏览器管理器，用于管理每个会话的浏览器实例"""
    
    def __init__(self):
        # 存储会话 ID 到浏览器实例的映射
        self.browsers: Dict[str, BrowserTool] = {}
        # 存储会话 ID 到锁的映射，用于并发控制
        self.locks: Dict[str, asyncio.Lock] = {}
    
    async def create_browser(self, session_id: str) -> BrowserTool:
        """创建浏览器实例"""
        # 确保会话的锁存在
        if session_id not in self.locks:
            self.locks[session_id] = asyncio.Lock()
        
        async with self.locks[session_id]:
            if session_id not in self.browsers:
                # 创建新的浏览器实例
                browser = BrowserTool()
                # 初始化浏览器
                await browser._ensure_browser()
                self.browsers[session_id] = browser
        
        return self.browsers[session_id]
    
    async def get_browser(self, session_id: str) -> Optional[BrowserTool]:
        """获取浏览器实例"""
        if session_id not in self.browsers:
            # 如果浏览器实例不存在，创建一个
            return await self.create_browser(session_id)
        
        # 确保浏览器实例是活跃的
        browser = self.browsers[session_id]
        await browser._ensure_browser()
        
        return browser
    
    async def close_browser(self, session_id: str):
        """关闭浏览器实例"""
        if session_id in self.locks:
            async with self.locks[session_id]:
                if session_id in self.browsers:
                    # 关闭浏览器
                    browser = self.browsers[session_id]
                    if browser._browser:
                        await browser._browser.close()
                    if browser._playwright:
                        await browser._playwright.stop()
                    # 从映射中移除
                    del self.browsers[session_id]
            # 移除锁
            del self.locks[session_id]
    
    async def close_all_browsers(self):
        """关闭所有浏览器实例"""
        for session_id in list(self.browsers.keys()):
            await self.close_browser(session_id)
