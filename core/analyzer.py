#!/usr/bin/env python3
"""
Simple Threat Analyzer
Author: Nitin Dhurve
"""

class ThreatAnalyzer:
    def __init__(self, config=None):
        self.config = config or {}
    
    def analyze(self, scan_result, prediction):
        """Basic threat analysis"""
        warnings = []
        
        # Check for suspicious elements
        webpage = scan_result.get('webpage', {})
        if webpage.get('has_forms'):
            warnings.append("Page contains forms")
        if webpage.get('has_password'):
            warnings.append("Page contains password fields")
        
        # SSL warnings
        ssl = scan_result.get('ssl', {})
        if not ssl.get('valid'):
            warnings.append("Invalid SSL certificate")
        
        return {
            'warnings': warnings,
            'threat_type': 'phishing' if prediction.get('is_phishing') else 'legitimate',
            'reputation': 0.5,
            'behavior': 0.5,
            'content': 0.5
        }
