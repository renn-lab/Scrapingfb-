import asyncio
import logging
import json
from contextlib import asynccontextmanager
from typing import Dict, Any, Optional
from app.core.config import settings
from wuying_agentbay_sdk import AgentBay
from wuying_agentbay_sdk.session_params import CreateSessionParams
from wuying_agentbay_sdk.browser.browser import BrowserOption
from playwright.async_api import async_playwright, Page, Browser

logger = logging.getLogger(__name__)

class AgentBayService:
    def __init__(self):
        self.api_key = settings.AGENTBAY_API_KEY
        if not self.api_key:
            logger.warning("AGENTBAY_API_KEY is not set.")

    @asynccontextmanager
    async def get_browser_session(self):
        """
        Yields a Playwright Page object connected to AgentBay cloud browser.
        Handles session creation, connection, and cleanup.
        """
        agent_bay = AgentBay(api_key=self.api_key)
        
        # 1. Create Session
        params = CreateSessionParams(image_id="browser_latest")
        session_result = agent_bay.create(params)
        
        if not session_result.success:
            raise RuntimeError(f"Failed to create AgentBay session: {session_result.error_message}")
            
        session = session_result.session
        playwright = None
        browser = None
        
        try:
            # 2. Initialize Browser
            ok = await session.browser.initialize_async(BrowserOption())
            if not ok:
                raise RuntimeError("AgentBay Browser initialization failed")
                
            endpoint_url = session.browser.get_endpoint_url()
            logger.info(f"Connected to AgentBay Browser at {endpoint_url}")

            # 3. Connect Playwright
            playwright = await async_playwright().start()
            browser = await playwright.chromium.connect_over_cdp(endpoint_url)
            context = await browser.new_context() # Create context to ensure clean slate
            page = await context.new_page()
            
            yield page
            
        finally:
            # Cleanup
            if browser:
                await browser.close()
            if playwright:
                await playwright.stop()
            
            # Delete remote session
            agent_bay.delete(session)

agentbay_service = AgentBayService()
