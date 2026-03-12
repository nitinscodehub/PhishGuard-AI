#!/usr/bin/env python3
"""
PhishGuard AI - Enterprise Phishing Detection System
Author: Nitin Dhurve (Central University of Jammu)
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent))

from core.scanner import URLScanner
from core.extractor import FeatureExtractor
from core.predictor import MLPredictor
from core.analyzer import ThreatAnalyzer
from utils.logger import setup_logging, info, success, error
from reports.generator import ReportGenerator

class PhishGuardAI:
    """Main PhishGuard AI Class"""
    
    def __init__(self):
        self.scanner = URLScanner()
        self.extractor = FeatureExtractor()
        self.predictor = MLPredictor()
        self.analyzer = ThreatAnalyzer()
        self.reporter = ReportGenerator()
        self.stats = {
            'urls_analyzed': 0,
            'phishing_detected': 0,
            'uptime': None
        }
        info("PhishGuard AI initialized successfully")
    
    async def analyze_url(self, url: str, deep_scan: bool = False):
        """Analyze a single URL"""
        info(f"Analyzing: {url}")
        
        # Scan the URL
        scan_result = await self.scanner.scan(url, deep_scan)
        
        # Extract features (simplified for now)
        features = self.extractor.extract(scan_result)
        
        # Get prediction (simplified)
        prediction = self.predictor.predict(features)
        
        # Analyze threat
        threat = self.analyzer.analyze(scan_result, prediction)
        
        # Calculate risk score
        risk_score = self._calculate_risk_score(prediction, threat)
        
        # Update stats
        self.stats['urls_analyzed'] += 1
        if risk_score > 50:
            self.stats['phishing_detected'] += 1
        
        result = {
            'url': url,
            'risk_score': risk_score,
            'risk_level': self._get_risk_level(risk_score),
            'is_phishing': risk_score > 50,
            'confidence': prediction.get('confidence', 0),
            'technical_details': scan_result,
            'warnings': threat.get('warnings', [])
        }
        
        success(f"Analysis complete - Risk: {risk_score}%")
        return result
    
    def _calculate_risk_score(self, prediction, threat):
        """Calculate risk score"""
        return prediction.get('probability', 0) * 100
    
    def _get_risk_level(self, score):
        if score >= 80: return 'critical'
        if score >= 60: return 'high'
        if score >= 40: return 'medium'
        if score >= 20: return 'low'
        return 'safe'
    
    def get_stats(self):
        return self.stats

# Simple CLI
async def main():
    if len(sys.argv) < 3:
        print("Usage: python phishguard.py analyze <url>")
        return
    
    command = sys.argv[1]
    if command == 'analyze':
        url = sys.argv[2]
        pg = PhishGuardAI()
        result = await pg.analyze_url(url)
        
        print("\n" + "="*50)
        print(f"URL: {result['url']}")
        print(f"Risk Score: {result['risk_score']}%")
        print(f"Risk Level: {result['risk_level'].upper()}")
        print(f"Phishing: {'⚠️ YES' if result['is_phishing'] else '✅ NO'}")
        print("="*50)
    elif command == 'serve':
        print("API server starting on port 8000...")
        # Import here to avoid circular imports
        import uvicorn
        from api.app import app
        uvicorn.run(app, host="0.0.0.0", port=8000)

if __name__ == "__main__":
    asyncio.run(main())
