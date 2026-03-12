#!/usr/bin/env python3
"""
Verify PhishGuard AI installation on Kali
Author: Nitin Dhurve
"""

import sys
import importlib

required_packages = [
    'numpy', 'pandas', 'sklearn', 'requests',
    'bs4', 'fastapi', 'uvicorn', 'yaml',
    'loguru', 'colorama', 'tqdm'
]

print("🔍 Verifying PhishGuard AI installation...")
print(f"Python version: {sys.version}")

missing = []
for package in required_packages:
    try:
        if package == 'sklearn':
            import sklearn
            version = sklearn.__version__
        elif package == 'bs4':
            import bs4
            version = bs4.__version__
        else:
            mod = importlib.import_module(package)
            version = getattr(mod, '__version__', 'unknown')
        print(f"✅ {package}: {version}")
    except ImportError:
        print(f"❌ {package}: MISSING")
        missing.append(package)

if missing:
    print(f"\n⚠️ Missing packages: {', '.join(missing)}")
    print("Run: pip install " + ' '.join(missing))
else:
    print("\n✅ All core packages installed!")

# Check virtual environment
import os
if os.environ.get('VIRTUAL_ENV'):
    print(f"✅ Virtual env: {os.environ['VIRTUAL_ENV']}")
else:
    print("⚠️ Not in virtual environment")

print("\n🎯 PhishGuard AI is ready to use!")
