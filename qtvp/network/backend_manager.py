# Simple backend manager for QTVP network server
import uuid, time

from ..core.backend import LocalBackend

class MultiBackendManager:
    """Manages multiple backend instances identified by unique IDs."""

    def __init__(self):
        self.backends: dict[str, dict]= {}

    def create(self, *args, **kwargs):
        backend_id = str(uuid.uuid4())
        backend = LocalBackend(*args, **kwargs)
        self.backends[backend_id] = {
            "backend": backend,
            "last_used": time.time(),
        }
        return backend_id
    
    def get(self, backend_id):
        entry = self.backends.get(backend_id)
        if not entry:
            return None
        entry["last_used"] = time.time()
        return entry["backend"]
    
    def delete(self, backend_id):
        self.backends.pop(backend_id, None)
    
    def cleanup(self, ttl: int = 60):
        now = time.time()
        expired = [bid for bid, info in self.backends.items() if now - info["last_used"] > ttl]
        for bid in expired:
            self.delete(bid)

### ??????

def cleanup_expired_backends(ttl: int = 60):
    now = time.time()
    expired = []
    for bid, info in list(backends.items()):
        b = info["backend"]
        if b.executed_circuit or (now - info["last_used"] > ttl):
            expired.append(bid)
    for bid in expired:
        delete_backend(bid)
from fastapi_utils.tasks import repeat_every

@app.on_event("startup")
@repeat_every(seconds=60)
def cleanup_task():
    cleanup_expired_backends(ttl=120)
