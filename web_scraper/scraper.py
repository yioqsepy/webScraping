"""
Web Scraper module for searching text on web pages.
"""
import re
from typing import List, Dict, Optional
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup


class WebScraper:
    """Web scraper for extracting text and searching within web pages."""

    AD_SELECTORS = [
        # Spanish newspapers paywalls
        '[class*="paywall"]', '[class*="pay-wall"]', '[class*="piano"]',
        '[class*="suscripcion"]', '[class*="suscriptor"]', '[class*="bloqueo"]',
        '[class*="bloque-contenido"]', '[class*="article-paywall"]',
        '[id*="paywall"]', '[id*="pay-wall"]', '[id*="suscripcion"]',
        '[data-component*="paywall"]', '[data-paywall]', '[data-tracking*="paywall"]',
        
        # Generic subscription/paywall
        '[class*="subscribe"]', '[class*="subscription"]', '[class*="premium"]',
        '[class*="member-only"]', '[class*="restricted"]', '[class*="locked"]',
        
        # Common ad containers
        '[class*="advertisement"]', '[class*="ad-container"]', '[class*="ad-wrapper"]',
        '[class*="adsbox"]', '[id*="google_ads"]', '[id*="ads"]', '[class*="ads-"]',
        '[data-ad]', '[data-advertisement]', '.sponsored', '[class*="sponsor"]',
        '[iframe src*="ads"]', '[iframe src*="doubleclick"]',
        
        # Newsletter popups
        '[class*="newsletter"]', '[class*="news-letter"]', '[class*="suscribete"]',
        '[id*="newsletter"]', '[data-component*="newsletter"]',
        
        # Cookie banners
        '[class*="cookie"]', '[id*="cookie"]', '[class*="gdpr"]', '[class*="consent"]',
        '[class*="cookie-banner"]', '[id*="cookie-banner"]', '[class*="cookies"]',
        
        # Floating elements
        '[class*="floating"]', '[class*="popup"]', '[class*="modal"]',
        '[class*="overlay"]', '[class*="banner"]', '[class*="sticky"]',
        '[class*="slide-up"]', '[class*="toast"]',
        
        # Social prompts
        '[class*="social-login"]', '[class*="social-register"]', '[class*="login-wall"]',
        
        # Generic
        '[class*="promo"]', '[class*="promotion"]', '[class*="cta-"]', '[class*="call-to-action"]',
    ]

    def __init__(self, timeout: int = 30):
        """Initialize the scraper."""
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'es-ES,es;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Cache-Control': 'max-age=0',
        })

    def validate_url(self, url: str) -> bool:
        """Validate if the URL is well-formed."""
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except Exception:
            return False

    def fetch_page(self, url: str, remove_ads: bool = False) -> Optional[str]:
        """Fetch the content of a web page."""
        if not self.validate_url(url):
            raise ValueError("Invalid URL format")

        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url

        try:
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            html = response.text

            if remove_ads:
                html = self.remove_ads(html)

            return html if html else ""
        except requests.RequestException as e:
            raise RuntimeError(f"Failed to fetch page: {str(e)}")

    def remove_ads(self, html: str) -> str:
        """Remove advertisement and paywall elements from HTML."""
        soup = self.parse_html(html)

        for selector in self.AD_SELECTORS:
            try:
                elements = soup.select(selector)
                for element in elements:
                    element.decompose()
            except Exception:
                continue

        for tag in soup.find_all(True):
            style = tag.get('style', '')
            if 'display:none' in style or 'visibility:hidden' in style:
                tag.decompose()
                continue
            
            class_attr = tag.get('class', [])
            id_attr = tag.get('id', '') or ''
            
            if isinstance(class_attr, list):
                class_id_str = ' '.join(class_attr) + ' ' + id_attr
            else:
                class_id_str = str(class_attr) + ' ' + id_attr
            
            class_id_str = class_id_str.lower()
            
            ad_keywords = ['paywall', 'subscribe', 'suscrib', 'promo', 'popup', 'banner', 'sticky', 'fixed']
            if any(kw in class_id_str for kw in ad_keywords):
                if tag.name not in ['html', 'body', 'main', 'article', 'section']:
                    tag.decompose()

        return str(soup)

    def parse_html(self, html: str) -> BeautifulSoup:
        """Parse HTML content."""
        return BeautifulSoup(html, 'lxml')

    def extract_text(self, html: str) -> str:
        """Extract all text from HTML."""
        soup = self.parse_html(html)
        
        for selector in self.AD_SELECTORS:
            try:
                for elem in soup.select(selector):
                    elem.decompose()
            except Exception:
                continue
        
        for tag in soup.find_all(True):
            if tag.name in ['script', 'style', 'nav', 'footer', 'header']:
                tag.decompose()
        
        text = soup.get_text(separator='\n', strip=True)
        
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        text = '\n'.join(lines)
        
        return text

    def search_text(self, html: str, query: str, context_chars: int = 100) -> List[Dict]:
        """Search for text matches in HTML."""
        if not query or not query.strip():
            return []

        soup = self.parse_html(html)
        
        for selector in self.AD_SELECTORS:
            try:
                for elem in soup.select(selector):
                    elem.decompose()
            except Exception:
                continue
        
        text_content = soup.get_text(separator=' ', strip=True)

        pattern = re.compile(re.escape(query), re.IGNORECASE)
        matches = []

        for match in pattern.finditer(text_content):
            start = max(0, match.start() - context_chars)
            end = min(len(text_content), match.end() + context_chars)

            context_start = text_content[start:match.start()].strip()
            context_match = match.group()
            context_end = text_content[match.end():end].strip()

            matches.append({
                'position': match.start(),
                'match': context_match,
                'context': f"...{context_start}[{context_match}]{context_end}...",
                'full_context': text_content[start:end]
            })

        return matches

    def get_page_info(self, html: str) -> Dict:
        """Get basic page information."""
        soup = self.parse_html(html)
        title = "No title"
        if soup.title:
            title = soup.title.string if soup.title.string else "No title"

        meta_desc = soup.find('meta', attrs={'name': 'description'})
        meta_desc = meta_desc.get('content') if meta_desc is not None else None

        return {
            'title': title,
            'description': meta_desc,
            'has_article': soup.find('article') is not None
        }