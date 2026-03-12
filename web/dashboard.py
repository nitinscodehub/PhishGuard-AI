#!/usr/bin/env python3
"""
Simple Web Dashboard for PhishGuard AI
Author: Nitin Dhurve
"""

from fastapi import FastAPI, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
import uvicorn
from pathlib import Path
import os

import sys
sys.path.append(str(Path(__file__).parent.parent))

from phishguard import PhishGuardAI

app = FastAPI()

# Ensure templates directory exists
templates_dir = Path("web/templates")
templates_dir.mkdir(parents=True, exist_ok=True)

# Create the HTML template file
index_file = templates_dir / "index.html"
if not index_file.exists():
    html_content = """<!DOCTYPE html>
<html>
<head>
    <title>PhishGuard AI</title>
    <style>
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            margin: 0;
            padding: 20px;
        }
        .container {
            max-width: 800px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            padding: 30px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
        }
        h1 {
            color: #667eea;
            text-align: center;
        }
        .input-group {
            display: flex;
            gap: 10px;
            margin: 20px 0;
        }
        input {
            flex: 1;
            padding: 12px;
            border: 2px solid #e0e0e0;
            border-radius: 8px;
            font-size: 16px;
        }
        button {
            padding: 12px 24px;
            background: #667eea;
            color: white;
            border: none;
            border-radius: 8px;
            cursor: pointer;
            font-size: 16px;
            transition: background 0.3s;
        }
        button:hover {
            background: #764ba2;
        }
        .result {
            margin-top: 20px;
            padding: 20px;
            border-radius: 8px;
            display: none;
            animation: slideIn 0.3s ease;
        }
        @keyframes slideIn {
            from {
                opacity: 0;
                transform: translateY(-20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }
        .safe { 
            background: #d4edda; 
            color: #155724;
            border-left: 4px solid #28a745;
        }
        .phishing { 
            background: #f8d7da; 
            color: #721c24;
            border-left: 4px solid #dc3545;
        }
        .footer {
            text-align: center;
            margin-top: 30px;
            color: #666;
            font-size: 0.9em;
        }
        .loading {
            text-align: center;
            padding: 20px;
        }
        .loading-spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #667eea;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto 10px;
        }
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
        .stats {
            display: flex;
            justify-content: space-around;
            margin: 20px 0;
            padding: 15px;
            background: #f8f9fa;
            border-radius: 10px;
        }
        .stat-item {
            text-align: center;
        }
        .stat-value {
            font-size: 24px;
            font-weight: bold;
            color: #667eea;
        }
        .stat-label {
            color: #666;
            font-size: 12px;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🛡️ PhishGuard AI</h1>
        <p style="text-align: center;">Enterprise Phishing Detection System</p>
        <p style="text-align: center; color: #666;">by Nitin Dhurve (Central University of Jammu)</p>
        
        <div class="stats">
            <div class="stat-item">
                <div class="stat-value" id="totalScans">0</div>
                <div class="stat-label">Total Scans</div>
            </div>
            <div class="stat-item">
                <div class="stat-value" id="phishingDetected">0</div>
                <div class="stat-label">Phishing Detected</div>
            </div>
            <div class="stat-item">
                <div class="stat-value" id="accuracy">99%</div>
                <div class="stat-label">Accuracy</div>
            </div>
        </div>
        
        <div class="input-group">
            <input type="url" id="urlInput" placeholder="Enter URL to analyze (e.g., https://google.com)" value="https://google.com">
            <button onclick="analyze()">Analyze</button>
        </div>
        
        <div id="loading" class="loading" style="display: none;">
            <div class="loading-spinner"></div>
            <p>Analyzing URL... This may take a few seconds.</p>
        </div>
        
        <div id="result" class="result"></div>
        
        <div class="footer">
            <p>⚠️ Only scan URLs you own or have permission to test</p>
            <p style="margin-top: 10px; font-size: 0.8em;">PhishGuard AI v1.0 | Built with ❤️ by Nitin Dhurve</p>
        </div>
    </div>
    
    <script>
        let scanCount = 0;
        let phishingCount = 0;
        
        async function analyze() {
            const url = document.getElementById('urlInput').value;
            if (!url) {
                alert('Please enter a URL');
                return;
            }
            
            // Show loading
            document.getElementById('loading').style.display = 'block';
            document.getElementById('result').style.display = 'none';
            
            try {
                const response = await fetch('/api/analyze', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({url: url})
                });
                
                const data = await response.json();
                
                // Update stats
                scanCount++;
                document.getElementById('totalScans').textContent = scanCount;
                
                if (data.is_phishing) {
                    phishingCount++;
                    document.getElementById('phishingDetected').textContent = phishingCount;
                }
                
                // Hide loading
                document.getElementById('loading').style.display = 'none';
                
                // Show result
                const resultDiv = document.getElementById('result');
                resultDiv.className = 'result ' + (data.is_phishing ? 'phishing' : 'safe');
                
                let warningsHtml = '';
                if (data.warnings && data.warnings.length) {
                    warningsHtml = '<p><strong>⚠️ Warnings:</strong></p><ul>' + 
                        data.warnings.map(w => '<li>' + w + '</li>').join('') + 
                        '</ul>';
                }
                
                resultDiv.innerHTML = `
                    <h3>${data.is_phishing ? '⚠️ PHISHING DETECTED' : '✅ SAFE'}</h3>
                    <p><strong>URL:</strong> ${data.url}</p>
                    <p><strong>Risk Score:</strong> ${data.risk_score}%</p>
                    <p><strong>Risk Level:</strong> <span style="font-weight: bold; color: ${getRiskColor(data.risk_level)}">${data.risk_level.toUpperCase()}</span></p>
                    <p><strong>Confidence:</strong> ${(data.confidence * 100).toFixed(1)}%</p>
                    ${warningsHtml}
                `;
                
                resultDiv.style.display = 'block';
                
            } catch (error) {
                document.getElementById('loading').style.display = 'none';
                document.getElementById('result').style.display = 'block';
                document.getElementById('result').className = 'result';
                document.getElementById('result').innerHTML = `<p style="color: red;">❌ Error: ${error.message}</p>`;
            }
        }
        
        function getRiskColor(level) {
            switch(level.toLowerCase()) {
                case 'critical': return '#dc3545';
                case 'high': return '#fd7e14';
                case 'medium': return '#ffc107';
                case 'low': return '#17a2b8';
                default: return '#28a745';
            }
        }
        
        // Auto-analyze Google on load
        window.onload = function() {
            setTimeout(analyze, 500);
        };
    </script>
</body>
</html>"""
    index_file.write_text(html_content)

# Initialize templates
templates = Jinja2Templates(directory=str(templates_dir))

@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/api/analyze")
async def analyze(request: Request):
    try:
        data = await request.json()
        url = data.get('url')
        
        if not url:
            return {"error": "No URL provided"}
        
        pg = PhishGuardAI()
        result = await pg.analyze_url(url)
        return result
    except Exception as e:
        return {"error": str(e), "is_phishing": False, "risk_score": 0}

if __name__ == "__main__":
    print("\n" + "="*50)
    print("🚀 PhishGuard AI Web Dashboard")
    print("="*50)
    print("👤 Author: Nitin Dhurve")
    print("🏛️  Institution: Central University of Jammu")
    print("📊 Version: 1.0.0")
    print("-"*50)
    print("🌐 Dashboard: http://localhost:5000")
    print("🔌 API Endpoint: http://localhost:5000/api/analyze")
    print("="*50 + "\n")
    
    uvicorn.run(app, host="0.0.0.0", port=5000)
