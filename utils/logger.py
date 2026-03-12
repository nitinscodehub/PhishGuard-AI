#!/usr/bin/env python3
"""
Simple Logger for PhishGuard AI
Author: Nitin Dhurve (Central University of Jammu)
"""

import logging
import sys
from datetime import datetime
from pathlib import Path

# Create logs directory
log_dir = Path("logs")
log_dir.mkdir(exist_ok=True)

# Define custom log level (between WARNING and INFO)
CUSTOM_LEVEL = 25
logging.addLevelName(CUSTOM_LEVEL, 'SUCCESS')

class CustomLogger:
    """Simple logger with colors"""
    
    # ANSI color codes
    GREY = '\033[90m'
    BLUE = '\033[94m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    RESET = '\033[0m'
    
    def __init__(self, name="phishguard"):
        self.name = name
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)
        
        # Remove existing handlers
        self.logger.handlers.clear()
        
        # Console handler
        console = logging.StreamHandler(sys.stdout)
        console.setLevel(logging.DEBUG)
        console.setFormatter(self.ConsoleFormatter())
        self.logger.addHandler(console)
        
        # File handler
        log_file = log_dir / f"{name}_{datetime.now().strftime('%Y%m%d')}.log"
        file_handler = logging.FileHandler(log_file)
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(logging.Formatter(
            '%(asctime)s - %(levelname)s - %(message)s'
        ))
        self.logger.addHandler(file_handler)
    
    class ConsoleFormatter(logging.Formatter):
        """Custom formatter with colors"""
        
        def format(self, record):
            timestamp = datetime.now().strftime('%H:%M:%S')
            
            # Color by level
            if record.levelno >= logging.ERROR:
                color = CustomLogger.RED
                level = "ERROR"
            elif record.levelno >= logging.WARNING:
                color = CustomLogger.YELLOW
                level = "WARN"
            elif record.levelno >= CUSTOM_LEVEL:
                color = CustomLogger.GREEN
                level = "DONE"
            elif record.levelno >= logging.INFO:
                color = CustomLogger.BLUE
                level = "INFO"
            else:
                color = CustomLogger.GREY
                level = "DEBUG"
            
            return f"{CustomLogger.GREY}[{timestamp}]{CustomLogger.RESET} {color}[{level}]{CustomLogger.RESET} {record.getMessage()}"
    
    def debug(self, msg):
        self.logger.debug(msg)
    
    def info(self, msg):
        self.logger.info(msg)
    
    def warning(self, msg):
        self.logger.warning(msg)
    
    def error(self, msg):
        self.logger.error(msg)
    
    def success(self, msg):
        self.logger.log(CUSTOM_LEVEL, msg)

# Create global logger instance
_logger = CustomLogger()

# Export convenience functions
def debug(msg): _logger.debug(msg)
def info(msg): _logger.info(msg)
def warning(msg): _logger.warning(msg)
def error(msg): _logger.error(msg)
def success(msg): _logger.success(msg)
def setup_logging(): return _logger

__all__ = ['debug', 'info', 'warning', 'error', 'success', 'setup_logging']
