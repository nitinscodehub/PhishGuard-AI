🛡️ PhishGuard AI
AI-Powered Phishing Detection & Protection System

<img width="1920" height="888" alt="Screenshot From 2026-03-12 14-56-52" src="https://github.com/user-attachments/assets/34f9ddb8-70cd-46ab-ac47-eedf5108cb91" />


📌 Overview

PhishGuard AI is a cybersecurity tool designed to detect and prevent phishing attacks, malicious URLs, and suspicious email content.

The system analyzes URLs, domains, and content patterns to identify potential phishing attempts and warn users before they become victims of cyber fraud.

This project is developed as a cybersecurity learning and research project.

🎯 Key Features

🔍 URL & Domain Analysis
Detect suspicious and malicious domains.

📧 Email Content Inspection
Scan email content for phishing indicators.

🌐 Malicious Link Detection
Identify suspicious URLs embedded in emails or messages.

🧠 AI-Assisted Detection
Rule-based and AI-assisted phishing detection logic.

📊 Threat Intelligence Checks
Cross-check domains with threat databases.

⚡ Security Alerts
Warn users when phishing patterns are detected.

⚙️ How It Works

1️⃣ User inputs a URL, domain, or email content
2️⃣ System performs domain reputation analysis
3️⃣ Content is scanned for phishing indicators
4️⃣ Suspicious links are detected
5️⃣ Risk analysis and alerts are generated

🛠 Tech Stack
Programming Language

Python

Security Techniques

URL analysis

Content inspection

Domain reputation checks

Libraries

requests

regex

security APIs (optional)

🛠️ Installation Options
Option 1: Quick Install
pip install -r requirements.txt
python phishguard.py --help
Option 2: Virtual Environment (Recommended)
python -m venv venv

# Linux / Mac
source venv/bin/activate

# Windows
venv\Scripts\activate

pip install -r requirements.txt
Option 3: Docker
docker build -t phishguard .
docker run -p 8000:8000 -p 5000:5000 phishguard
📂 Project Structure
PhishGuard-AI/
├── phishguard.py        # Main CLI tool
├── web/
│   └── dashboard.py     # Web interface
├── core/
│   ├── scanner.py       # URL scanner
│   └── predictor.py     # ML models
└── requirements.txt     # Dependencies
🚀 Usage

Analyze a URL:

python phishguard.py analyze https://example.com

Batch scanning example:

python phishguard.py batch urls.txt
🧪 Test URLs
Safe URLs
python phishguard.py analyze https://google.com
python phishguard.py analyze https://github.com
Suspicious URLs (Testing)
python phishguard.py analyze http://paypal.com.verify.tk
python phishguard.py analyze http://apple-id-verify.xyz
python phishguard.py analyze http://192.168.1.1/login
🔐 Use Cases

• Email phishing detection
• Cybersecurity learning projects
• Threat intelligence analysis
• Security awareness demonstrations
• Penetration testing research

⚠️ Disclaimer

This tool is developed only for educational purposes and authorized security testing.

Do not use this tool for illegal activities.

👨‍💻 Author

Nitin Dhurve
Cybersecurity Student
Central University of Jammu

GitHub
https://github.com/nitinscodehub

📄 License

MIT License – Free for educational and research use.

⭐ Support

If you like this project, consider giving it a ⭐ star on GitHub.

Made with ❤️ at Central University of Jammu 🏛️
