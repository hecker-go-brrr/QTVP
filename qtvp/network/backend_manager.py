# Simple backend manager for QTVP network server
import uuid, time

from ..core.backend import LocalBackend

class MultiBackendManager:
    """Manages multiple backend instances identified by unique IDs."""

    def __init__(self):
        self.backends: dict[str, dict]= {}
    
    def __len__(self):
        return len(self.backends)

    def create(self, n_bits, sender, receiver):
        backend_id = str(uuid.uuid4())
        backend = LocalBackend(n_bits, sender, receiver)
        self.backends[backend_id] = {
            "backend": backend,
            "last_used": time.time(),
        }
        return backend_id
    
    def get_ids(self):
        return [{
            "backend_id": bid, 
            "last_used": info["last_used"], 
            "executed": info["backend"].executed_circuit
            } for bid, info in self.backends.items()]
    
    def has_id(self, backend_id):
        return backend_id in self.backends
    
    def get(self, backend_id):
        entry = self.backends.get(backend_id)
        if not entry:
            return None
        entry["last_used"] = time.time()
        return entry["backend"]
    
    def delete(self, backend_id):
        del self.backends[backend_id]
    
    def shutdown(self):
        self.backends.clear()
    
    def cleanup(self, ttl: int = 60):
        now = time.time()
        expired = [bid for bid, info in self.backends.items() if now - info["last_used"] > ttl]
        for bid in expired:
            print("Cleaning up backend:", bid)
            self.delete(bid)