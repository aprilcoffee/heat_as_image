#!/usr/bin/env python3
"""
Monitor script for Parler TTS service
Automatically restarts the service if it crashes
"""

import subprocess
import time
import signal
import sys
import os
import logging
from pathlib import Path

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('parler_monitor.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

class ParlerMonitor:
    def __init__(self):
        self.script_path = Path(__file__).parent / "parler.py"
        self.process = None
        self.restart_count = 0
        self.max_restarts = 10
        self.restart_delay = 5  # seconds
        
    def start_parler(self):
        """Start the Parler TTS service"""
        try:
            logger.info("Starting Parler TTS service...")
            self.process = subprocess.Popen(
                [sys.executable, str(self.script_path)],
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True
            )
            logger.info(f"Parler TTS started with PID: {self.process.pid}")
            return True
        except Exception as e:
            logger.error(f"Failed to start Parler TTS: {e}")
            return False
    
    def is_running(self):
        """Check if the process is still running"""
        if self.process is None:
            return False
        
        # Check if process is still alive
        if self.process.poll() is None:
            return True
        
        # Process has terminated, get exit code
        exit_code = self.process.returncode
        logger.warning(f"Parler TTS process terminated with exit code: {exit_code}")
        
        # Get any error output
        try:
            stderr_output = self.process.stderr.read()
            if stderr_output:
                logger.error(f"Parler TTS stderr: {stderr_output}")
        except:
            pass
            
        return False
    
    def stop_parler(self):
        """Stop the Parler TTS service gracefully"""
        if self.process and self.process.poll() is None:
            try:
                logger.info("Stopping Parler TTS service...")
                self.process.terminate()
                self.process.wait(timeout=10)
                logger.info("Parler TTS stopped gracefully")
            except subprocess.TimeoutExpired:
                logger.warning("Force killing Parler TTS process...")
                self.process.kill()
                self.process.wait()
            except Exception as e:
                logger.error(f"Error stopping Parler TTS: {e}")
    
    def monitor(self):
        """Main monitoring loop"""
        logger.info("Parler TTS Monitor started")
        logger.info(f"Monitoring: {self.script_path}")
        logger.info("Press Ctrl+C to stop monitoring")
        print("-" * 50)
        
        try:
            while True:
                if not self.is_running():
                    if self.restart_count >= self.max_restarts:
                        logger.error(f"Maximum restart attempts ({self.max_restarts}) reached. Stopping monitor.")
                        break
                    
                    logger.warning(f"Parler TTS crashed. Restarting... (attempt {self.restart_count + 1}/{self.max_restarts})")
                    
                    if self.start_parler():
                        self.restart_count += 1
                        logger.info(f"Restart successful. Total restarts: {self.restart_count}")
                    else:
                        logger.error("Failed to restart Parler TTS")
                        time.sleep(self.restart_delay)
                else:
                    # Reset restart count if running successfully for a while
                    if self.restart_count > 0:
                        logger.info("Parler TTS running stably. Resetting restart count.")
                        self.restart_count = 0
                
                time.sleep(5)  # Check every 5 seconds
                
        except KeyboardInterrupt:
            logger.info("Monitor interrupted by user")
        except Exception as e:
            logger.error(f"Monitor error: {e}")
        finally:
            self.stop_parler()
            logger.info("Monitor stopped")

def signal_handler(signum, frame):
    """Handle Ctrl+C gracefully"""
    logger.info("Signal received - Shutting down gracefully...")
    sys.exit(0)

def main():
    # Set up signal handler
    signal.signal(signal.SIGINT, signal_handler)
    
    monitor = ParlerMonitor()
    monitor.monitor()

if __name__ == "__main__":
    main() 