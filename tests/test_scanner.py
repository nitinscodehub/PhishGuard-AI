#!/usr/bin/env python3
"""
Unit Tests for PhishGuard AI
Author: Nitin Dhurve (Central University of Jammu)
"""

import pytest
import asyncio
import json
from unittest.mock import Mock, patch, AsyncMock
from datetime import datetime

from core.scanner import URLScanner
from core.extractor import FeatureExtractor
from core.predictor import MLPredictor
from phishguard import PhishGuardAI

# ============================================
# Test Configuration
# ============================================

@pytest.fixture
def scanner():
    """Create scanner instance"""
    return URLScanner()

@pytest.fixture
def extractor():
    """Create extractor instance"""
    return FeatureExtractor()

@pytest.fixture
def predictor():
    """Create predictor instance"""
    return MLPredictor()

@pytest.fixture
def phishguard():
    """Create PhishGuard instance"""
    return PhishGuardAI()

# ============================================
# Scanner Tests
# ============================================

@pytest.mark.asyncio
async def test_scanner_valid_url(scanner):
    """Test scanning a valid URL"""
    url = "https://google.com"
    result = await scanner.scan(url)
    
    assert result['url'] == url
    assert 'network' in result
    assert 'ssl' in result
    assert 'webpage' in result
    assert result['status'] == 'completed'

@pytest.mark.asyncio
async def test_scanner_invalid_url(scanner):
    """Test scanning an invalid URL"""
    url = "not-a-url"
    result = await scanner.scan(url)
    
    assert 'error' in result
    assert result['status'] == 'failed'

@pytest.mark.asyncio
async def test_scanner_deep_scan(scanner):
    """Test deep scanning"""
    url = "https://example.com"
    result = await scanner.scan(url, deep_scan=True)
    
    assert 'javascript' in result
    assert 'forms' in result
    assert 'external_links' in result

@pytest.mark.asyncio
async def test_network_info(scanner):
    """Test network info extraction"""
    hostname = "google.com"
    result = await scanner._check_network_info(hostname)
    
    assert 'ip_addresses' in result
    assert len(result['ip_addresses']) > 0

def test_ssl_certificate(scanner):
    """Test SSL certificate check"""
    result = asyncio.run(scanner._check_ssl_certificate("google.com"))
    
    assert 'valid' in result
    assert 'issuer' in result

# ============================================
# Extractor Tests
# ============================================

def test_feature_extraction(extractor):
    """Test feature extraction"""
    scan_result = {
        'url': 'https://google.com',
        'url_structure': {
            'has_ip': False,
            'has_port': False,
            'url_length': 20
        },
        'whois': {
            'domain_age_days': 3650
        }
    }
    
    features = extractor.extract(scan_result)
    
    assert len(features) == 230  # Should have 230 features
    assert isinstance(features, np.ndarray)

def test_url_features(extractor):
    """Test URL feature extraction"""
    scan_result = {
        'url': 'https://paypal.com.security-verify.tk/login',
        'url_structure': {
            'has_ip': False,
            'has_port': False,
            'is_suspicious_tld': True,
            'has_suspicious_keywords': True,
            'url_length': 45
        }
    }
    
    features = extractor.extract(scan_result)
    
    # Check specific features
    assert features[25] == 0  # has_ip
    assert features[36] == 1  # suspicious_tld
    assert features[37] == 1  # suspicious_keywords

def test_entropy_calculation(extractor):
    """Test entropy calculation"""
    text = "abcdefghijklmnopqrstuvwxyz"
    entropy = extractor._calculate_entropy(text)
    
    assert entropy > 4.0  # High entropy for random text

# ============================================
# Predictor Tests
# ============================================

def test_model_initialization(predictor):
    """Test model initialization"""
    assert len(predictor.models) > 0
    assert 'xgboost' in predictor.models
    assert 'random_forest' in predictor.models

def test_prediction(predictor):
    """Test prediction with dummy features"""
    features = np.random.rand(230)  # Random features
    
    result = predictor.predict(features)
    
    assert 'is_phishing' in result
    assert 'probability' in result
    assert 'confidence' in result
    assert 0 <= result['probability'] <= 1

def test_rule_based_fallback(predictor):
    """Test rule-based fallback"""
    features = np.array([100] + [0]*229)  # Long URL
    
    result = predictor._rule_based_fallback(features)
    
    assert result['models_used'] == ['rule_based']
    assert 0 <= result['probability'] <= 1

def test_model_performance(predictor):
    """Test model performance tracking"""
    X_test = np.random.rand(10, 230)
    y_test = np.random.randint(0, 2, 10)
    
    metrics = predictor.evaluate(X_test, y_test)
    
    assert 'ensemble' in metrics
    assert 'accuracy' in metrics['ensemble']

# ============================================
# Integration Tests
# ============================================

@pytest.mark.asyncio
async def test_phishguard_analysis(phishguard):
    """Test complete analysis pipeline"""
    url = "https://google.com"
    result = await phishguard.analyze_url(url)
    
    assert result['url'] == url
    assert 'risk_score' in result
    assert 'risk_level' in result
    assert 'technical_details' in result
    assert 'performance' in result

@pytest.mark.asyncio
async def test_phishguard_batch_analysis(phishguard):
    """Test batch analysis"""
    urls = [
        "https://google.com",
        "https://facebook.com",
        "https://twitter.com"
    ]
    
    results = await phishguard.analyze_batch(urls, batch_size=2)
    
    assert 'results' in results
    assert 'summary' in results
    assert len(results['results']) == len(urls)

def test_risk_score_calculation(phishguard):
    """Test risk score calculation"""
    prediction = {'probability': 0.8}
    threat_analysis = {
        'reputation': 0.7,
        'behavior': 0.6,
        'content': 0.5
    }
    
    score = phishguard._calculate_risk_score(prediction, threat_analysis)
    
    assert 0 <= score <= 100

def test_risk_level_mapping(phishguard):
    """Test risk level mapping"""
    assert phishguard._get_risk_level(90) == 'critical'
    assert phishguard._get_risk_level(70) == 'high'
    assert phishguard._get_risk_level(50) == 'medium'
    assert phishguard._get_risk_level(30) == 'low'
    assert phishguard._get_risk_level(10) == 'safe'

# ============================================
# Performance Tests
# ============================================

@pytest.mark.benchmark
@pytest.mark.asyncio
async def test_scan_performance(scanner, benchmark):
    """Test scan performance"""
    
    async def run_scan():
        return await scanner.scan("https://google.com")
    
    result = await benchmark(run_scan)
    assert result['status'] == 'completed'

@pytest.mark.asyncio
async def test_concurrent_scans(scanner):
    """Test concurrent scanning"""
    urls = ["https://google.com", "https://facebook.com", "https://twitter.com"]
    
    tasks = [scanner.scan(url) for url in urls]
    results = await asyncio.gather(*tasks)
    
    assert len(results) == len(urls)
    for result in results:
        assert result['status'] == 'completed'

# ============================================
# Edge Cases
# ============================================

@pytest.mark.asyncio
async def test_scanner_timeout(scanner):
    """Test scanner timeout"""
    url = "https://very-slow-server.com"
    
    with patch('aiohttp.ClientSession.get', side_effect=asyncio.TimeoutError):
        result = await scanner.scan(url)
        assert 'error' in result

@pytest.mark.asyncio
async def test_scanner_redirects(scanner):
    """Test redirect handling"""
    url = "https://httpbin.org/redirect/5"
    result = await scanner.scan(url)
    
    assert 'redirects' in result
    assert len(result['redirects']) > 0

def test_feature_extraction_missing_data(extractor):
    """Test feature extraction with missing data"""
    scan_result = {}  # Empty result
    
    features = extractor.extract(scan_result)
    
    assert len(features) == 230
    assert not np.isnan(features).any()  # No NaN values

# ============================================
# Security Tests
# ============================================

@pytest.mark.asyncio
async def test_malicious_url_detection(phishguard):
    """Test detection of malicious URLs"""
    malicious_urls = [
        "http://paypal.com.verify-account.tk/login",
        "https://secure-apple-id.xyz/update",
        "http://192.168.1.1/banking"
    ]
    
    for url in malicious_urls:
        result = await phishguard.analyze_url(url)
        assert result['risk_score'] > 50  # Should be high risk

@pytest.mark.asyncio
async def test_safe_url_detection(phishguard):
    """Test detection of safe URLs"""
    safe_urls = [
        "https://google.com",
        "https://github.com",
        "https://stackoverflow.com"
    ]
    
    for url in safe_urls:
        result = await phishguard.analyze_url(url)
        assert result['risk_score'] < 30  # Should be low risk

# ============================================
# Run Tests
# ============================================

if __name__ == "__main__":
    pytest.main(["-v", "--tb=short", __file__])