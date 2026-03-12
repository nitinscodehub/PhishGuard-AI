#!/usr/bin/env python3
"""
Advanced URL Scanner Module for Kali Linux
Author: Nitin Dhurve (Central University of Jammu)
"""

import asyncio
import aiohttp
import socket
import ssl
from urllib.parse import urlparse
import subprocess
import sys
from datetime import datetime
import re
import json
from typing import Dict, List, Optional, Tuple

# Try to import optional dependencies
try:
    from playwright.async_api import async_playwright
    PLAYWRIGHT_AVAILABLE = True
except ImportError:
    PLAYWRIGHT_AVAILABLE = False

try:
    from selenium import webdriver
    from selenium.webdriver.chrome.options import Options
    SELENIUM_AVAILABLE = True
except ImportError:
    SELENIUM_AVAILABLE = False

class URLScanner:
    """Main URL Scanner Class - Compatible with original code"""
    
    def __init__(self, config: dict = None):
        self.config = config or {}
        self.has_playwright = PLAYWRIGHT_AVAILABLE
        self.has_selenium = SELENIUM_AVAILABLE
        
        # Check browser availability
        if not self.has_playwright and not self.has_selenium:
            print("⚠️  Warning: No browser automation available. Deep scan disabled.")
    
    async def scan(self, url: str, deep_scan: bool = False) -> Dict:
        """Main scan method - compatible with original interface"""
        
        result = {
            'url': url,
            'timestamp': datetime.now().isoformat(),
            'status': 'completed'
        }
        
        try:
            # Basic info always available
            result['basic_info'] = await self._get_basic_info(url)
            
            # Network info
            result['network'] = await self._get_network_info(url)
            
            # SSL info
            result['ssl'] = await self._get_ssl_info(url)
            
            # Webpage info
            result['webpage'] = await self._get_webpage_info(url)
            
            # Deep scan if requested and available
            if deep_scan:
                if self.has_playwright:
                    result['deep_scan'] = await self._playwright_scan(url)
                elif self.has_selenium:
                    result['deep_scan'] = await self._selenium_scan(url)
                else:
                    result['deep_scan'] = {'error': 'Deep scan unavailable - install playwright'}
            
            return result
            
        except Exception as e:
            return {
                'url': url,
                'timestamp': datetime.now().isoformat(),
                'status': 'failed',
                'error': str(e)
            }
    
    async def _get_basic_info(self, url: str) -> Dict:
        """Get basic URL information"""
        info = {}
        parsed = urlparse(url)
        
        # Parse URL
        info['scheme'] = parsed.scheme
        info['netloc'] = parsed.netloc
        info['path'] = parsed.path
        info['params'] = parsed.params
        info['query'] = parsed.query
        info['fragment'] = parsed.fragment
        
        # Basic metrics
        info['url_length'] = len(url)
        info['num_dots'] = url.count('.')
        info['num_hyphens'] = url.count('-')
        info['num_slashes'] = url.count('/')
        info['num_params'] = len(parsed.query.split('&')) if parsed.query else 0
        
        return info
    
    async def _get_network_info(self, url: str) -> Dict:
        """Get network information"""
        info = {}
        parsed = urlparse(url)
        host = parsed.netloc or parsed.path
        
        try:
            # DNS lookup
            info['ip'] = socket.gethostbyname(host)
            
            # Try reverse DNS
            try:
                info['reverse_dns'] = socket.gethostbyaddr(info['ip'])[0]
            except:
                info['reverse_dns'] = None
                
        except Exception as e:
            info['error'] = str(e)
        
        return info
    
    async def _get_ssl_info(self, url: str) -> Dict:
        """Get SSL certificate information"""
        info = {'valid': False}
        parsed = urlparse(url)
        host = parsed.netloc or parsed.path
        
        if parsed.scheme != 'https':
            info['note'] = 'Not HTTPS'
            return info
        
        try:
            ctx = ssl.create_default_context()
            with ctx.wrap_socket(socket.socket(), server_hostname=host) as s:
                s.settimeout(5)
                s.connect((host, 443))
                cert = s.getpeercert()
                
                info['valid'] = True
                info['issuer'] = dict(x[0] for x in cert['issuer'])
                info['subject'] = dict(x[0] for x in cert['subject'])
                info['version'] = cert['version']
                info['expiry'] = cert['notAfter']
                
        except Exception as e:
            info['error'] = str(e)
        
        return info
    
    async def _get_webpage_info(self, url: str) -> Dict:
        """Get webpage information via HTTP"""
        info = {}
        
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(url, timeout=10, allow_redirects=True) as response:
                    info['status'] = response.status
                    info['headers'] = dict(response.headers)
                    info['server'] = response.headers.get('Server', 'Unknown')
                    info['content_type'] = response.headers.get('Content-Type', 'Unknown')
                    
                    # Get content (first 100KB)
                    content = await response.content.read(102400)
                    info['content_length'] = len(content)
                    
                    # Basic content analysis
                    content_str = content.decode('utf-8', errors='ignore').lower()
                    info['has_forms'] = '<form' in content_str
                    info['has_password'] = 'password' in content_str
                    info['has_iframes'] = '<iframe' in content_str
                    
        except Exception as e:
            info['error'] = str(e)
        
        return info
    
    async def _playwright_scan(self, url: str) -> Dict:
        """Deep scan using Playwright"""
        if not self.has_playwright:
            return {'error': 'Playwright not available'}
        
        try:
            async with async_playwright() as p:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
                
                # Navigate
                await page.goto(url, wait_until='networkidle', timeout=30000)
                
                # Get page info
                result = {
                    'title': await page.title(),
                    'url': page.url,
                    'content_length': len(await page.content()),
                    'screenshot': 'available'  # Would save actual screenshot
                }
                
                # Get console logs
                console_logs = []
                page.on('console', lambda msg: console_logs.append(f"{msg.type}: {msg.text}"))
                result['console_logs'] = console_logs[:10]
                
                await browser.close()
                return result
                
        except Exception as e:
            return {'error': str(e)}
    
    async def _selenium_scan(self, url: str) -> Dict:
        """Deep scan using Selenium (fallback)"""
        if not self.has_selenium:
            return {'error': 'Selenium not available'}
        
        try:
            options = Options()
            options.add_argument('--headless')
            options.add_argument('--no-sandbox')
            
            driver = webdriver.Chrome(options=options)
            driver.get(url)
            
            result = {
                'title': driver.title,
                'url': driver.current_url,
                'page_source_length': len(driver.page_source)
            }
            
            driver.quit()
            return result
            
        except Exception as e:
            return {'error': str(e)}

class KaliScanner(URLScanner):
    """Backward compatibility class"""
    pass

__all__ = ['URLScanner', 'KaliScanner']
