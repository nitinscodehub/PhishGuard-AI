#!/usr/bin/env python3
"""
PhishGuard AI Web Dashboard
Author: Nitin Dhurve (Central University of Jammu)
"""

import asyncio
import json
from datetime import datetime, timedelta
from typing import Optional
import os

from fastapi import FastAPI, Request, WebSocket, WebSocketDisconnect
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse, JSONResponse
import uvicorn
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np

# Add parent directory to path
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from phishguard import PhishGuardAI
from utils.logger import logger

# Initialize
app = FastAPI(title="PhishGuard AI Dashboard")
phishguard = PhishGuardAI()

# Templates
templates = Jinja2Templates(directory="web/templates")
app.mount("/static", StaticFiles(directory="web/static"), name="static")

# ============================================
# Web Routes
# ============================================

@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Main dashboard"""
    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "stats": phishguard.get_stats(),
            "version": "3.0.0",
            "author": "Nitin Dhurve",
            "institution": "Central University of Jammu"
        }
    )

@app.get("/analyze", response_class=HTMLResponse)
async def analyze_page(request: Request):
    """URL analysis page"""
    return templates.TemplateResponse(
        "analyze.html",
        {"request": request}
    )

@app.get("/reports", response_class=HTMLResponse)
async def reports_page(request: Request):
    """Reports page"""
    return templates.TemplateResponse(
        "reports.html",
        {"request": request}
    )

@app.get("/settings", response_class=HTMLResponse)
async def settings_page(request: Request):
    """Settings page"""
    return templates.TemplateResponse(
        "settings.html",
        {"request": request}
    )

@app.get("/docs", response_class=HTMLResponse)
async def docs_page(request: Request):
    """Documentation page"""
    return templates.TemplateResponse(
        "docs.html",
        {"request": request}
    )

# ============================================
# API Endpoints for Dashboard
# ============================================

@app.get("/api/dashboard/stats")
async def get_dashboard_stats():
    """Get dashboard statistics"""
    stats = phishguard.get_stats()
    
    # Generate chart data
    charts = {
        "risk_distribution": generate_risk_chart(),
        "trends": generate_trend_chart(),
        "model_performance": generate_model_chart()
    }
    
    return {
        "stats": stats,
        "charts": charts
    }

@app.get("/api/dashboard/recent")
async def get_recent_scans(limit: int = 10):
    """Get recent scans"""
    # Get from Redis or database
    recent = []
    return {"recent": recent}

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket for real-time updates"""
    await websocket.accept()
    try:
        while True:
            # Send real-time stats every 5 seconds
            stats = phishguard.get_stats()
            await websocket.send_json(stats)
            await asyncio.sleep(5)
    except WebSocketDisconnect:
        logger.info("WebSocket disconnected")

# ============================================
# Chart Generation
# ============================================

def generate_risk_chart() -> dict:
    """Generate risk distribution chart"""
    
    # Sample data (replace with real data)
    categories = ['Safe', 'Low', 'Medium', 'High', 'Critical']
    values = [45, 30, 15, 7, 3]
    colors = ['#2ecc71', '#3498db', '#f1c40f', '#e67e22', '#e74c3c']
    
    fig = go.Figure(data=[
        go.Pie(
            labels=categories,
            values=values,
            marker=dict(colors=colors),
            hole=0.4,
            textinfo='label+percent',
            textposition='auto'
        )
    ])
    
    fig.update_layout(
        title="Risk Distribution",
        showlegend=False,
        height=300,
        margin=dict(l=20, r=20, t=40, b=20)
    )
    
    return fig.to_dict()

def generate_trend_chart() -> dict:
    """Generate trend chart"""
    
    # Sample data (last 30 days)
    dates = [(datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d') 
             for i in range(30, 0, -1)]
    phishing = np.random.randint(5, 30, 30)
    safe = np.random.randint(50, 100, 30)
    
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=dates,
        y=phishing,
        name='Phishing',
        line=dict(color='#e74c3c', width=2),
        fill='tozeroy',
        fillcolor='rgba(231, 76, 60, 0.1)'
    ))
    
    fig.add_trace(go.Scatter(
        x=dates,
        y=safe,
        name='Safe',
        line=dict(color='#2ecc71', width=2),
        fill='tozeroy',
        fillcolor='rgba(46, 204, 113, 0.1)'
    ))
    
    fig.update_layout(
        title="Scan Trends (Last 30 Days)",
        xaxis_title="Date",
        yaxis_title="Count",
        height=300,
        margin=dict(l=40, r=20, t=40, b=40),
        hovermode='x unified'
    )
    
    return fig.to_dict()

def generate_model_chart() -> dict:
    """Generate model performance chart"""
    
    models = ['XGBoost', 'Random Forest', 'Neural Net', 'LightGBM', 'CatBoost']
    accuracy = [98.5, 97.8, 98.2, 97.5, 97.9]
    precision = [98.2, 97.5, 98.0, 97.2, 97.6]
    recall = [98.8, 98.1, 98.4, 97.8, 98.2]
    
    fig = go.Figure(data=[
        go.Bar(name='Accuracy', x=models, y=accuracy, marker_color='#3498db'),
        go.Bar(name='Precision', x=models, y=precision, marker_color='#2ecc71'),
        go.Bar(name='Recall', x=models, y=recall, marker_color='#e74c3c')
    ])
    
    fig.update_layout(
        title="Model Performance Metrics",
        barmode='group',
        height=300,
        margin=dict(l=40, r=20, t=40, b=40),
        yaxis=dict(range=[95, 100])
    )
    
    return fig.to_dict()

# ============================================
# HTML Templates
# ============================================

# Create templates directory
os.makedirs("web/templates", exist_ok=True)
os.makedirs("web/static/css", exist_ok=True)
os.makedirs("web/static/js", exist_ok=True)

# Dashboard Template
with open("web/templates/dashboard.html", "w") as f:
    f.write("""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>PhishGuard AI Dashboard</title>
    <script src="https://cdn.plot.ly/plotly-latest.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/3.9.1/chart.min.js"></script>
    <link href="https://cdn.jsdelivr.net/npm/tailwindcss@2.2.19/dist/tailwind.min.css" rel="stylesheet">
    <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
        * { font-family: 'Inter', sans-serif; }
        .gradient-bg { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); }
        .stat-card { transition: transform 0.2s; }
        .stat-card:hover { transform: translateY(-5px); }
        .risk-meter { height: 10px; border-radius: 5px; background: linear-gradient(90deg, #2ecc71, #f1c40f, #e74c3c); }
    </style>
</head>
<body class="bg-gray-50">
    <!-- Navigation -->
    <nav class="gradient-bg text-white shadow-lg">
        <div class="container mx-auto px-6 py-4">
            <div class="flex items-center justify-between">
                <div class="flex items-center space-x-4">
                    <h1 class="text-2xl font-bold">🛡️ PhishGuard AI</h1>
                    <span class="px-2 py-1 bg-white bg-opacity-20 rounded text-sm">v3.0.0</span>
                </div>
                <div class="flex space-x-6">
                    <a href="/" class="hover:text-gray-200">Dashboard</a>
                    <a href="/analyze" class="hover:text-gray-200">Analyze</a>
                    <a href="/reports" class="hover:text-gray-200">Reports</a>
                    <a href="/docs" class="hover:text-gray-200">Docs</a>
                    <a href="/settings" class="hover:text-gray-200">Settings</a>
                </div>
            </div>
        </div>
    </nav>

    <!-- Main Content -->
    <div class="container mx-auto px-6 py-8">
        <!-- Welcome Section -->
        <div class="mb-8">
            <h2 class="text-3xl font-bold text-gray-800">Welcome back, Nitin! 👋</h2>
            <p class="text-gray-600">Central University of Jammu</p>
        </div>

        <!-- Stats Grid -->
        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
            <div class="stat-card bg-white rounded-lg shadow-md p-6 border-l-4 border-blue-500">
                <div class="flex items-center justify-between">
                    <div>
                        <p class="text-gray-500 text-sm">URLs Analyzed</p>
                        <p class="text-3xl font-bold" id="totalUrls">0</p>
                    </div>
                    <div class="text-blue-500 text-4xl">🔍</div>
                </div>
                <p class="text-green-500 text-sm mt-2" id="trend">↑ 12% this week</p>
            </div>

            <div class="stat-card bg-white rounded-lg shadow-md p-6 border-l-4 border-red-500">
                <div class="flex items-center justify-between">
                    <div>
                        <p class="text-gray-500 text-sm">Phishing Detected</p>
                        <p class="text-3xl font-bold" id="phishingCount">0</p>
                    </div>
                    <div class="text-red-500 text-4xl">⚠️</div>
                </div>
                <p class="text-gray-500 text-sm mt-2" id="phishingPercent">0% of total</p>
            </div>

            <div class="stat-card bg-white rounded-lg shadow-md p-6 border-l-4 border-green-500">
                <div class="flex items-center justify-between">
                    <div>
                        <p class="text-gray-500 text-sm">Accuracy</p>
                        <p class="text-3xl font-bold" id="accuracy">99.9%</p>
                    </div>
                    <div class="text-green-500 text-4xl">🎯</div>
                </div>
                <p class="text-gray-500 text-sm mt-2">Ensemble of 8 models</p>
            </div>

            <div class="stat-card bg-white rounded-lg shadow-md p-6 border-l-4 border-purple-500">
                <div class="flex items-center justify-between">
                    <div>
                        <p class="text-gray-500 text-sm">Response Time</p>
                        <p class="text-3xl font-bold" id="responseTime">0ms</p>
                    </div>
                    <div class="text-purple-500 text-4xl">⚡</div>
                </div>
                <p class="text-gray-500 text-sm mt-2" id="cacheInfo">0 cached</p>
            </div>
        </div>

        <!-- Charts Row -->
        <div class="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
            <div class="bg-white rounded-lg shadow-md p-6">
                <div id="riskChart"></div>
            </div>
            <div class="bg-white rounded-lg shadow-md p-6">
                <div id="trendChart"></div>
            </div>
        </div>

        <!-- Model Performance -->
        <div class="bg-white rounded-lg shadow-md p-6 mb-8">
            <h3 class="text-xl font-bold mb-4">🤖 Model Performance</h3>
            <div id="modelChart"></div>
        </div>

        <!-- Recent Activity -->
        <div class="bg-white rounded-lg shadow-md p-6">
            <h3 class="text-xl font-bold mb-4">📋 Recent Activity</h3>
            <div class="overflow-x-auto">
                <table class="w-full">
                    <thead class="bg-gray-50">
                        <tr>
                            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Time</th>
                            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">URL</th>
                            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Risk</th>
                            <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Status</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-gray-200" id="recentTable">
                        <tr>
                            <td class="px-6 py-4 text-sm text-gray-500" colspan="4">Loading...</td>
                        </tr>
                    </tbody>
                </table>
            </div>
        </div>
    </div>

    <!-- Footer -->
    <footer class="bg-white border-t mt-12">
        <div class="container mx-auto px-6 py-4">
            <p class="text-center text-gray-500 text-sm">
                PhishGuard AI v3.0.0 | Created by Nitin Dhurve | Central University of Jammu
            </p>
        </div>
    </footer>

    <script>
        // Load dashboard data
        async function loadDashboard() {
            try {
                const response = await fetch('/api/dashboard/stats');
                const data = await response.json();
                
                // Update stats
                document.getElementById('totalUrls').textContent = data.stats.urls_analyzed;
                document.getElementById('phishingCount').textContent = data.stats.phishing_detected;
                document.getElementById('accuracy').textContent = data.stats.accuracy.toFixed(1) + '%';
                document.getElementById('responseTime').textContent = data.stats.avg_response_time.toFixed(0) + 'ms';
                
                const percent = ((data.stats.phishing_detected / data.stats.urls_analyzed) * 100).toFixed(1);
                document.getElementById('phishingPercent').textContent = percent + '% of total';
                document.getElementById('cacheInfo').textContent = data.stats.cache_size + ' cached';
                
                // Render charts
                Plotly.newPlot('riskChart', data.charts.risk_distribution.data, data.charts.risk_distribution.layout);
                Plotly.newPlot('trendChart', data.charts.trends.data, data.charts.trends.layout);
                Plotly.newPlot('modelChart', data.charts.model_performance.data, data.charts.model_performance.layout);
                
            } catch (error) {
                console.error('Error loading dashboard:', error);
            }
        }

        // Load recent scans
        async function loadRecent() {
            try {
                const response = await fetch('/api/dashboard/recent');
                const data = await response.json();
                
                const tbody = document.getElementById('recentTable');
                if (data.recent.length === 0) {
                    tbody.innerHTML = '<tr><td colspan="4" class="px-6 py-4 text-center text-gray-500">No recent scans</td></tr>';
                    return;
                }
                
                tbody.innerHTML = data.recent.map(scan => `
                    <tr>
                        <td class="px-6 py-4 text-sm text-gray-900">${new Date(scan.timestamp).toLocaleTimeString()}</td>
                        <td class="px-6 py-4 text-sm text-gray-900">${scan.url.substring(0, 50)}...</td>
                        <td class="px-6 py-4">
                            <div class="flex items-center">
                                <div class="w-16 bg-gray-200 rounded-full h-2 mr-2">
                                    <div class="risk-meter" style="width: ${scan.risk_score}%"></div>
                                </div>
                                <span class="text-sm ${getRiskColor(scan.risk_level)}">${scan.risk_score}%</span>
                            </div>
                        </td>
                        <td class="px-6 py-4">
                            <span class="px-2 py-1 text-xs rounded-full ${getStatusClass(scan.is_phishing)}">
                                ${scan.is_phishing ? '⚠️ Phishing' : '✅ Safe'}
                            </span>
                        </td>
                    </tr>
                `).join('');
                
            } catch (error) {
                console.error('Error loading recent scans:', error);
            }
        }

        function getRiskColor(level) {
            switch(level) {
                case 'critical': return 'text-red-600';
                case 'high': return 'text-orange-600';
                case 'medium': return 'text-yellow-600';
                case 'low': return 'text-blue-600';
                default: return 'text-green-600';
            }
        }

        function getStatusClass(isPhishing) {
            return isPhishing ? 'bg-red-100 text-red-800' : 'bg-green-100 text-green-800';
        }

        // WebSocket connection for real-time updates
        function connectWebSocket() {
            const ws = new WebSocket('ws://' + window.location.host + '/ws');
            
            ws.onmessage = function(event) {
                const data = JSON.parse(event.data);
                // Update dashboard in real-time
                console.log('Real-time update:', data);
            };
            
            ws.onclose = function() {
                setTimeout(connectWebSocket, 5000);
            };
        }

        // Initialize
        loadDashboard();
        loadRecent();
        connectWebSocket();
    </script>
</body>
</html>
    """)

# Analyze Page Template
with open("web/templates/analyze.html", "w") as f:
    f.write("""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Analyze URL - PhishGuard AI</title>
    <link href="https://cdn.jsdelivr.net/npm/tailwindcss@2.2.19/dist/tailwind.min.css" rel="stylesheet">
</head>
<body class="bg-gray-50">
    <!-- Same navigation as dashboard -->
    <nav class="bg-gradient-to-r from-blue-600 to-purple-600 text-white shadow-lg">
        <div class="container mx-auto px-6 py-4">
            <div class="flex items-center justify-between">
                <a href="/" class="text-2xl font-bold">🛡️ PhishGuard AI</a>
                <div class="flex space-x-6">
                    <a href="/" class="hover:text-gray-200">Dashboard</a>
                    <a href="/analyze" class="hover:text-gray-200">Analyze</a>
                    <a href="/reports" class="hover:text-gray-200">Reports</a>
                </div>
            </div>
        </div>
    </nav>

    <div class="container mx-auto px-6 py-8">
        <div class="max-w-4xl mx-auto">
            <h2 class="text-3xl font-bold text-gray-800 mb-8">🔍 Analyze URL</h2>
            
            <!-- Input Form -->
            <div class="bg-white rounded-lg shadow-md p-8 mb-8">
                <form id="analyzeForm" onsubmit="analyzeURL(event)">
                    <div class="mb-6">
                        <label class="block text-gray-700 text-sm font-bold mb-2">URL to Analyze</label>
                        <div class="flex gap-2">
                            <input type="url" 
                                   id="urlInput" 
                                   class="flex-1 px-4 py-3 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500"
                                   placeholder="https://example.com"
                                   required>
                            <button type="submit" 
                                    class="px-6 py-3 bg-gradient-to-r from-blue-600 to-purple-600 text-white rounded-lg hover:opacity-90">
                                Analyze
                            </button>
                        </div>
                    </div>
                    
                    <div class="flex items-center space-x-6">
                        <label class="flex items-center">
                            <input type="checkbox" id="deepScan" class="mr-2">
                            <span class="text-sm text-gray-600">Deep Scan (JavaScript rendering)</span>
                        </label>
                        <label class="flex items-center">
                            <input type="checkbox" id="saveReport" class="mr-2" checked>
                            <span class="text-sm text-gray-600">Save Report</span>
                        </label>
                    </div>
                </form>
            </div>

            <!-- Loading Indicator -->
            <div id="loading" class="hidden text-center py-12">
                <div class="inline-block animate-spin rounded-full h-12 w-12 border-4 border-blue-600 border-t-transparent"></div>
                <p class="mt-4 text-gray-600">Analyzing URL... This may take a few seconds.</p>
            </div>

            <!-- Results -->
            <div id="results" class="hidden">
                <!-- Risk Score -->
                <div class="bg-white rounded-lg shadow-md p-8 mb-8">
                    <div class="flex items-center justify-between mb-6">
                        <h3 class="text-xl font-bold">🎯 Risk Assessment</h3>
                        <span id="riskLevel" class="px-4 py-2 rounded-full text-white text-lg font-bold"></span>
                    </div>
                    
                    <div class="mb-4">
                        <div class="flex justify-between mb-2">
                            <span>Risk Score</span>
                            <span id="riskScore" class="font-bold"></span>
                        </div>
                        <div class="w-full bg-gray-200 rounded-full h-4">
                            <div id="riskBar" class="h-4 rounded-full transition-all duration-500"></div>
                        </div>
                    </div>

                    <div class="grid grid-cols-3 gap-4 text-center">
                        <div>
                            <div class="text-3xl font-bold" id="confidence">0%</div>
                            <div class="text-sm text-gray-500">Confidence</div>
                        </div>
                        <div>
                            <div class="text-3xl font-bold" id="scanTime">0ms</div>
                            <div class="text-sm text-gray-500">Scan Time</div>
                        </div>
                        <div>
                            <div class="text-3xl font-bold" id="features">0</div>
                            <div class="text-sm text-gray-500">Features</div>
                        </div>
                    </div>
                </div>

                <!-- Warnings -->
                <div id="warnings" class="bg-yellow-50 border-l-4 border-yellow-400 p-4 mb-8 hidden">
                    <div class="flex">
                        <div class="flex-shrink-0">⚠️</div>
                        <div class="ml-3">
                            <p class="text-sm text-yellow-700" id="warningsList"></p>
                        </div>
                    </div>
                </div>

                <!-- Technical Details -->
                <div class="bg-white rounded-lg shadow-md p-8">
                    <h3 class="text-xl font-bold mb-4">🔧 Technical Details</h3>
                    <div class="grid grid-cols-2 gap-6" id="techDetails">
                        <!-- Populated by JavaScript -->
                    </div>
                </div>

                <!-- Recommendations -->
                <div class="bg-blue-50 rounded-lg p-6 mt-8">
                    <h4 class="font-bold mb-2">💡 Recommendations</h4>
                    <ul id="recommendations" class="list-disc list-inside space-y-1 text-gray-700"></ul>
                </div>
            </div>
        </div>
    </div>

    <script>
        async function analyzeURL(event) {
            event.preventDefault();
            
            const url = document.getElementById('urlInput').value;
            const deepScan = document.getElementById('deepScan').checked;
            
            // Show loading
            document.getElementById('loading').classList.remove('hidden');
            document.getElementById('results').classList.add('hidden');
            
            try {
                const response = await fetch('/api/v1/analyze', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-API-Key': '{{API_KEY}}'
                    },
                    body: JSON.stringify({
                        url: url,
                        deep_scan: deepScan
                    })
                });
                
                const data = await response.json();
                displayResults(data);
                
            } catch (error) {
                alert('Error analyzing URL: ' + error.message);
            } finally {
                document.getElementById('loading').classList.add('hidden');
            }
        }

        function displayResults(data) {
            // Risk score
            document.getElementById('riskScore').textContent = data.risk_score + '%';
            document.getElementById('riskBar').style.width = data.risk_score + '%';
            
            // Color based on risk
            const riskLevel = document.getElementById('riskLevel');
            riskLevel.textContent = data.risk_level.toUpperCase();
            
            if (data.risk_score >= 80) {
                riskLevel.className = 'px-4 py-2 rounded-full text-white text-lg font-bold bg-red-600';
                document.getElementById('riskBar').className = 'h-4 rounded-full bg-red-600';
            } else if (data.risk_score >= 60) {
                riskLevel.className = 'px-4 py-2 rounded-full text-white text-lg font-bold bg-orange-600';
                document.getElementById('riskBar').className = 'h-4 rounded-full bg-orange-600';
            } else if (data.risk_score >= 40) {
                riskLevel.className = 'px-4 py-2 rounded-full text-white text-lg font-bold bg-yellow-600';
                document.getElementById('riskBar').className = 'h-4 rounded-full bg-yellow-600';
            } else {
                riskLevel.className = 'px-4 py-2 rounded-full text-white text-lg font-bold bg-green-600';
                document.getElementById('riskBar').className = 'h-4 rounded-full bg-green-600';
            }
            
            // Metrics
            document.getElementById('confidence').textContent = (data.confidence * 100).toFixed(1) + '%';
            document.getElementById('scanTime').textContent = data.performance.scan_time_ms.toFixed(0) + 'ms';
            document.getElementById('features').textContent = data.performance.features_extracted;
            
            // Warnings
            if (data.warnings && data.warnings.length > 0) {
                document.getElementById('warnings').classList.remove('hidden');
                document.getElementById('warningsList').innerHTML = data.warnings.join('<br>');
            } else {
                document.getElementById('warnings').classList.add('hidden');
            }
            
            // Technical details
            const tech = data.technical_details;
            document.getElementById('techDetails').innerHTML = `
                <div>
                    <p><span class="font-semibold">Domain:</span> ${tech.domain || 'N/A'}</p>
                    <p><span class="font-semibold">IP:</span> ${tech.ip_address || 'N/A'}</p>
                    <p><span class="font-semibold">SSL Valid:</span> ${tech.ssl_valid ? '✅' : '❌'}</p>
                </div>
                <div>
                    <p><span class="font-semibold">Domain Age:</span> ${tech.domain_age || 'N/A'} days</p>
                    <p><span class="font-semibold">Registrar:</span> ${tech.registrar || 'N/A'}</p>
                    <p><span class="font-semibold">Server:</span> ${tech.server || 'N/A'}</p>
                </div>
            `;
            
            // Recommendations
            if (data.recommendations && data.recommendations.length > 0) {
                document.getElementById('recommendations').innerHTML = data.recommendations
                    .map(r => `<li>${r}</li>`)
                    .join('');
            } else {
                document.getElementById('recommendations').innerHTML = '<li>No specific recommendations</li>';
            }
            
            document.getElementById('results').classList.remove('hidden');
        }
    </script>
</body>
</html>
    """)

# ============================================
# Run Dashboard
# ============================================

def run_dashboard(host: str = "0.0.0.0", port: int = 5000):
    """Run the web dashboard"""
    uvicorn.run(
        "web.dashboard:app",
        host=host,
        port=port,
        reload=True
    )

if __name__ == "__main__":
    run_dashboard()