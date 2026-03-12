#!/usr/bin/env python3
"""
Simple Report Generator
Author: Nitin Dhurve
"""

import json
from datetime import datetime

class ReportGenerator:
    def __init__(self, config=None):
        self.config = config or {}
    
    def generate_html(self, scan_data):
        """Generate simple HTML report"""
        html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <title>PhishGuard AI Report</title>
            <style>
                body {{ font-family: Arial; padding: 20px; }}
                .safe {{ color: green; }}
                .phishing {{ color: red; }}
                .card {{ border: 1px solid #ddd; padding: 15px; margin: 10px 0; }}
            </style>
        </head>
        <body>
            <h1>🛡️ PhishGuard AI Security Report</h1>
            <p>Generated: {datetime.now().isoformat()}</p>
            <div class="card">
                <h2>URL: {scan_data.get('url', 'N/A')}</h2>
                <p>Risk Score: {scan_data.get('risk_score', 0)}%</p>
                <p>Status: <span class="{'safe' if not scan_data.get('is_phishing') else 'phishing'}">
                    {'SAFE' if not scan_data.get('is_phishing') else 'PHISHING DETECTED'}
                </span></p>
            </div>
        </body>
        </html>
        """
        return html
    
    def generate_pdf(self, scan_data):
        return self.generate_html(scan_data)
