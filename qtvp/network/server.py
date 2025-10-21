# The server implementation for QTVP
# Implementation is provided via a simple API
import io
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.responses import Response, JSONResponse
from fastapi_utils.tasks import repeat_every

from .backend_manager import MultiBackendManager
from .responses import *
from ..core.teleporter import MultiByteTeleporter, StringTeleporter

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Note that the backend will be initialized when RealtimeBackend instance is called
    backends = MultiBackendManager()
    app.state.backends = backends
    # This will hold teleporter instances and data (see below)
    app.state.teleporter = None
    app.state.teleported_data = None

    @repeat_every(seconds=60)
    def cleanup_task():
        backends.cleanup(ttl=120)

    await cleanup_task()
    yield
    backends.shutdown()

app = FastAPI(lifespan=lifespan)

@app.get("/")
def root():
    return get_response(200, msg = "QTVP Backend Server is running.")

@app.get("/backend/info")
def backend_info():
    return {
        **get_response(220),
        "backends_count": len(app.state.backends),
        "backend_ids": app.state.backends.get_ids()
    }

@app.post("/backend")
def init_backend(req: BackendInit):    
    backend_id = app.state.backends.create(req.n_bits, req.sender, req.receiver)
    return { **get_response(200, msg = "Backend initialized"), "id": backend_id }

@app.get("/backend/{id}/meta")
def get_backend_meta(id: str):
    backend = app.state.backends.get(id)
    if not backend:
        return get_response(401)
    return { **get_response(200, msg = "Backend metadata retrieved"), "meta": backend.meta }

@app.post("/backend/{id}/write_data")
def write_data(id: str, req: WriteData):
    backend = app.state.backends.get(id)
    if not backend:
        return get_response(401)
    if backend.executed_circuit:
        return get_response(402)
    
    backend.write_data(req.value, req.bit_pos)
    return get_response(200, msg = "Data written successfully into Qubits")

@app.post("/backend/{id}/create_bell_pairs")
def create_bell_pairs(id: str):
    backend = app.state.backends.get(id)
    if not backend:
        return get_response(401)
    if backend.executed_circuit:
        return get_response(402)
    
    backend.create_bell_pairs()
    return get_response(200, msg = "Bell pairs created")

@app.post("/backend/{id}/transmit_cbits")
def transmit_cbits(id: str):
    backend = app.state.backends.get(id)
    if not backend:
        return get_response(401)
    if backend.executed_circuit:
        return get_response(402)
    
    backend.transmit_cbits()
    return get_response(200, msg = "Classical bits transmitted")

@app.post("/backend/{id}/apply_correction")
def apply_correction(id: str, req: ApplyCorrection):
    backend = app.state.backends.get(id)
    if not backend:
        return get_response(401)
    if backend.executed_circuit:
        return get_response(402)
    
    backend.apply_correction(req.bit_pos)
    return get_response(200, msg = "Correction applied")

@app.post("/backend/{id}/measure_recv")
def measure_recv(id: str):
    backend = app.state.backends.get(id)
    if not backend:
        return get_response(401)
    if backend.executed_circuit:
        return get_response(402)
    
    backend.measure_recv()
    return get_response(200, msg = f"{backend.meta['receiver']}'s qubits measured")

@app.post("/backend/{id}/execute")
def execute_circuit(id: str):
    backend = app.state.backends.get(id)
    if not backend:
        return get_response(401)
    if backend.executed_circuit:
        return get_response(402)
    
    values = backend.execute()
    return { **get_response(200, msg = "Circuit executed"), "values": values }

@app.get("/backend/{id}/circuit",
         responses={200: {"content": {"image/png": {}}}},
          response_class=Response)
def get_circuit(id: str):
    backend = app.state.backends.get(id)
    if not backend:
        return JSONResponse(content=get_response(401))
    fig = backend.qc.draw(output='mpl')
    buf = io.BytesIO()
    fig.savefig(buf, format='png', bbox_inches='tight')
    buf.seek(0)
    try:
        import matplotlib.pyplot as plt
        plt.close(fig)
    except Exception:
        pass
    return Response(content=buf.getvalue(), media_type="image/png")

@app.delete("/backend/{id}")
def delete_backend(id: str):
    if not app.state.backends.has_id(id):
        return get_response(400, id=id)
    
    app.state.backends.delete(id)
    return get_response(200, msg = "Backend deleted")

# The above implementation is for interfacing when python client is used.
# For general clients, a simplified API will ensure faster transmission.
@app.post("/teleporter/")
def init_teleporter(req: TeleporterInit):
    if app.state.teleporter or app.state.teleported_data:
        return get_response(450)
    
    if req.kind == 'MultiByte':
        if not isinstance(req.bytes, tuple):
            return get_response(452, kind=req.kind)
        app.state.teleporter = MultiByteTeleporter(
            req.bytes, req.sender, req.receiver
        )
    elif req.kind == 'String':
        if not isinstance(req.bytes, str):
            return get_response(452, kind=req.kind)
        app.state.teleporter = StringTeleporter(
            req.bytes, req.sender, req.receiver
        )
    else:
        return get_response(451)
    
    return get_response(200, msg = "Teleporter initialized")

@app.post("/teleporter/teleport")
def teleport_data():
    teleporter = app.state.teleporter
    if not teleporter:
        return get_response(453)
    if app.state.teleported_data:
        return get_response(455)
    
    app.state.teleported_data = teleporter.teleport()
    return get_response(200, msg = "Data teleported successfully")

@app.get("/teleporter/data")
def get_teleported_data():
    if not app.state.teleporter:
        return get_response(453)
    if not app.state.teleported_data:
        return get_response(454)
    
    return {
        **get_response(200, msg = "Teleported data retrieved"),
        "data": app.state.teleported_data
    }

@app.delete("/teleporter")
def delete_teleporter():
    if not app.state.teleporter:
        return get_response(453)
    
    app.state.teleporter = None
    app.state.teleported_data = None
    return get_response(200, msg = "Teleporter reset successfully")
