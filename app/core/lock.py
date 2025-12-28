import time
from threading import Lock

class RetrainingLock:
    """Thread-safe retraining cooldown manager"""
    
    def __init__(self, cooldown_seconds: int = 300):
        self._last_retrain = 0
        self._lock = Lock()
        self.cooldown_seconds = cooldown_seconds
    
    def can_retrain(self) -> bool:
        """Check if enough time has passed since last retraining"""
        with self._lock:
            now = time.time()
            if now - self._last_retrain > self.cooldown_seconds:
                self._last_retrain = now
                return True
            return False
    
    def get_time_until_next_retrain(self) -> float:
        """Get seconds until next retraining is allowed"""
        with self._lock:
            elapsed = time.time() - self._last_retrain
            remaining = max(0, self.cooldown_seconds - elapsed)
            return remaining

# Global instance
retraining_lock = RetrainingLock(cooldown_seconds=300)  # 5 minutes
