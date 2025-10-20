# The server implementation for QTVP
# Implementation is provided via a simple API
import io
from fastapi import FastAPI, Body
from fastapi.responses import Response
from .backend_manager import MultiBackendManager
from .responses import *

app = FastAPI()

# Note that the backend will be initialized when RealtimeBackend instance is called
backends = MultiBackendManager()

@app.get("/")
def root():
    return get_response(200, msg = "QTVP Backend Server is running.")

@app.post("/backend")
def init_backend(req: BackendInit):    
    backend_id = backends.create(req.n_bits, req.sender, req.receiver)
    return get_response(200, msg = "Backend initialized").update({"id": backend_id})

@app.get("/backend/{id}/meta")
def get_backend_meta(id: str):
    backend = backends.get(id)
    if not backend:
        return get_response(401)
    
    return get_response(200, msg = "Backend metadata retrieved").update({"meta": backend.meta})

@app.post("/backend/{id}/write_data")
def write_data(id: str, req: WriteData):
    backend = backends.get(id)
    if not backend:
        return get_response(401)
    if backend.executed_circuit:
        return get_response(402)
    
    backend.write_data(req.value, req.bit_pos)
    return get_response(200, msg = "Data written successfully into Qubits")

@app.post("/backend/{id}/create_bell_pairs")
def create_bell_pairs(id: str):
    backend = backends.get(id)
    if not backend:
        return get_response(401)
    if backend.executed_circuit:
        return get_response(402)
    
    backend.create_bell_pairs()
    return get_response(200, msg = "Bell pairs created")

@app.post("/backend/{id}/transmit_cbits")
def transmit_cbits(id: str):
    backend = backends.get(id)
    if not backend:
        return get_response(401)
    if backend.executed_circuit:
        return get_response(402)
    
    backend.transmit_cbits()
    return get_response(200, msg = "Classical bits transmitted")

@app.post("/backend/{id}/apply_correction")
def apply_correction(id: str, req: ApplyCorrection):
    backend = backends.get(id)
    if not backend:
        return get_response(401)
    if backend.executed_circuit:
        return get_response(402)
    
    backend.apply_correction(req.bit_pos)
    return get_response(200, msg = "Correction applied")

@app.post("/backend/{id}/measure_recv")
def measure_recv(id: str):
    backend = backends.get(id)
    if not backend:
        return get_response(401)
    if backend.executed_circuit:
        return get_response(402)
    
    backend.measure_recv()
    return get_response(200, msg = f"{backend.meta['receiver']}'s qubits measured")

@app.post("/backend/{id}/execute")
def execute_circuit(id: str):
    backend = backends.get(id)
    if not backend:
        return get_response(401)
    if backend.executed_circuit:
        return get_response(402)
    
    values = backend.execute()
    return get_response(200, msg = "Circuit executed").update({"values": values})

@app.get("/backend/{id}/circuit")
def get_circuit(id: str):
    backend = backends.get(id)
    if not backend:
        return get_response(401)
    if not backend.executed_circuit:
        return get_response(403)
    
    fig = backend.qc.draw(output='mpl')
    buf = io.BytesIO()
    fig.savefig(buf, format='png', bbox_inches='tight')
    buf.seek(0)
    try:
        import matplotlib.pyplot as plt
        plt.close(fig)
    except Exception:
        pass
    return Response(content=buf.getvalue(), media_type='image/png')

@app.delete("/backend/{id}")
def delete_backend(id: str):
    backend = backends.get(id)
    if not backend:
        return get_response(401)
    
    backends.delete(id)
    return get_response(200, msg = "Backend deleted")