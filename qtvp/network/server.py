# The server implementation for QTVP
# Implementation is provided via a simple API
import io
from fastapi import FastAPI, Body
from fastapi.responses import Response
from ..core.backend import LocalBackend

app = FastAPI()

# Note that the backend will be initialized when RealtimeBackend instance is called
backends = []

@app.get("/")
def root():
    return {
        "status": "Server is running",
    }

@app.post("/init/")
def init_backend(req: dict = Body(...)):
    singleBackend = LocalBackend(**req)
    backends.append(singleBackend)

    return {
        "status": "Backend initialized",
        "id": len(backends) - 1,
    }

@app.post("/backend/{id}/write_data/")
def write_data(id: int, req: dict = Body(...)):
    backend = backends[id]
    if backend.executed_circuit:
        return {
            "status": "Error: Circuit already executed. Please re-initialize the backend.",
        }
    backend.write_data(**req)
    return {
        "status": "Data written",
    }

@app.post("/backend/{id}/create_bell_pairs/")
def create_bell_pairs(id: int):
    backend = backends[id]
    if backend.executed_circuit:
        return {
            "status": "Error: Circuit already executed. Please re-initialize the backend.",
        }
    backend.create_bell_pairs()
    return {
        "status": "Bell pairs created",
    }

@app.post("/backend/{id}/transmit_cbits/")
def transmit_cbits(id: int):
    backend = backends[id]
    if backend.executed_circuit:
        return {
            "status": "Error: Circuit already executed. Please re-initialize the backend.",
        }
    backend.transmit_cbits()
    return {
        "status": "Classical bits transmitted",
    }

@app.post("/backend/{id}/apply_correction/")
def apply_correction(id: int, req: dict = Body(...)):
    backend = backends[id]
    if backend.executed_circuit:
        return {
            "status": "Error: Circuit already executed. Please re-initialize the backend.",
        }
    backend.apply_correction(**req)
    return {
        "status": "Correction applied",
    }

@app.post("/backend/{id}/measure_recv/")
def measure_recv(id: int):
    backend = backends[id]
    if backend.executed_circuit:
        return {
            "status": "Error: Circuit already executed. Please re-initialize the backend.",
        }
    backend.measure_recv()
    return {
        "status": "Measurement done",
    }

@app.post("/backend/{id}/execute/")
def execute_circuit(id: int):
    backend = backends[id]
    if backend.executed_circuit:
        return {
            "status": "Error: Circuit already executed. Please re-initialize the backend.",
        }
    values = backend.execute()
    return {
        "status": "Circuit executed",
        "values": values,
    }

@app.get("/backend/{id}/circuit/")
def get_circuit(id: int):
    backend = backends[id]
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

@app.delete("/backend/{id}/")
def delete_backend(id: int):
    if 0 <= id < len(backends):
        backends.pop(id)
        return {
            "status": "Backend deleted",
        }
    else:
        return {
            "status": "Error: Invalid backend ID",
        }