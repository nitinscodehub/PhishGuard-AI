#!/usr/bin/env python3
"""
Simple Feature Extractor for testing
Author: Nitin Dhurve
"""

import numpy as np

class FeatureExtractor:
    def __init__(self, config=None):
        self.config = config or {}
    
    def extract(self, scan_result):
        """Extract basic features"""
        features = []
        
        # URL length
        basic_info = scan_result.get('basic_info', {})
        features.append(basic_info.get('url_length', 0))
        
        # Number of dots
        features.append(basic_info.get('num_dots', 0))
        
        # Number of hyphens
        features.append(basic_info.get('num_hyphens', 0))
        
        # HTTPS
        features.append(1 if basic_info.get('scheme') == 'https' else 0)
        
        # Has IP? (simplified)
        url = scan_result.get('url', '')
        import re
        has_ip = 1 if re.search(r'\d+\.\d+\.\d+\.\d+', url) else 0
        features.append(has_ip)
        
        # Pad to 10 features
        while len(features) < 10:
            features.append(0)
        
        return np.array(features)
    
    def get_feature_names(self):
        return [f'feature_{i}' for i in range(10)]
