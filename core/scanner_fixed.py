#!/usr/bin/env python3
"""
Fixed Scanner for Kali Linux
Author: Nitin Dhurve (CU Jammu)
"""

import asyncio
import aiohttp
import socket
import ssl
from urllib.parse import urlparse
import subprocess
import sys

class KaliScanner:
    """Scanner optimized for Kali Linux"""
    
    def __init__(self):
        self.has_playwright = self._check_playwright()
        self.has_selenium = self._check_selenium()
        
    def _check_playwright(self):
        """Check if playwright is available"""
        try:
            import playwright
            return True
        except ImportError:
            return False
    
    def _check_selenium(self):
        """Check if selenium is available"""
        try:
            import selenium
            return True
        except ImportError:
            return False
    
    async def scan(self, url, deep_scan=False):
        """Scan URL with fallback options"""
        result = {
            'url': url,
            'basic_info': await self._get_basic_info(url)
        }
        
        if deep_scan and self.has_playwright:
            # Use playwright if available
            result['deep_scan'] = await self._playwright_scan(url)
        elif deep_scan and self.has_selenium:
            # Fallback to selenium
            result['deep_scan'] = await self._selenium_scan(url)
        else:
            # Basic scan only
            result['note'] = 'Deep scan not available - install playwright: pip install playwright && playwright install'
        
        return result
    
    async def _get_basic_info(self, url):
        """Get basic URL information without browser"""
        info = {}
        parsed = urlparse(url)
        
        # Basic socket info
        try:
            host = parsed.netloc or parsed.path
            ip = socket.gethostbyname(host)
            info['ip'] = ip
        except:
            info['ip'] = 'Unknown'
        
        # HTTP headers
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=5) as response:
                    info['status'] = response.status
                    info['headers'] = dict(response.headers)
                    info['server'] = response.headers.get('Server', 'Unknown')
        except:
            info['status'] = 'Failed to connect'
        
        return info
    
    async def _playwright_scan(self, url):
        """Use playwright for deep scan"""
        try:
            from playwright.async_api import async_playwright
            
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
                await page.goto(url, wait_until='networkidle')
                
                result = {
                    'title': await page.title(),
                    'content_length': len(await page.content()),
                    'screenshot': 'Taken'  # In real implementation, save screenshot
                }
                
                await browser.close()
                return result
        except Exception as e:
            return {'error': str(e)}
    
    async def _selenium_scan(self, url):
        """Use selenium for deep scan (fallback)"""
        try:
            from selenium import webdriver
            from selenium.webdriver.chrome.options import Options
            
            options = Options()
            options.add_argument('--headless')
            options.add_argument('--no-sandbox')
            
            driver = webdriver.Chrome(options=options)
            driver.get(url)
            
            result = {
                'title': driver.title,
                'url': driver.current_url
            }
            
            driver.quit()
            return result
        except Exception as e:
            return {'error': str(e)}

# Export for use
__all__ = ['KaliScanner']
