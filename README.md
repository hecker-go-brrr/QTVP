# Quantum Teleportation VPN Protocol (QTVP)

A protocol implementation for secure data transmission using quantum teleportation principles.

## Overview

QTVP uses quantum teleportation to securely transmit data between two parties (Alice and Bob) by combining quantum mechanics principles with classical encryption techniques.

## Protocol Structure

### Core Components

- **Frame System**: Implemented in [`QTVPFrame`](qtvp/protocol/frame.py ) class that handles:
  - Header encoding/decoding
  - Data encryption/decryption 
  - Quantum teleportation of messages

- **Teleportation System**: Multiple teleporter implementations:
  - [`QubitTeleporter`](qtvp/core/teleporter.py ) - Base teleportation
  - [`StringTeleporter`](qtvp/core/teleporter.py ) - String data teleportation
  - [`MultiByteTeleporter`](qtvp/core/teleporter.py ) - Multiple byte teleportation

- **Backend System**: Quantum circuit management:
  - [`LocalBackend`](qtvp/core/backend.py ) - Local quantum simulation
  - [`RealTimeBackend`](qtvp/core/backend.py ) - Remote quantum execution

## API Server Endpoints

### Backend Management

```
POST /backend
- Initialize new quantum backend
- Body: {n_bits, sender, receiver}

GET /backend/info 
- Get info about active backends

GET /backend/{id}/meta
- Get backend metadata

DELETE /backend/{id}
- Delete a backend instance
```

### Quantum Operations

```
POST /backend/{id}/write_data
- Write quantum data
- Body: {value, bit_pos}

POST /backend/{id}/create_bell_pairs
- Create entangled qubit pairs

POST /backend/{id}/transmit_cbits
- Measure and transmit classical bits

POST /backend/{id}/apply_correction
- Apply quantum corrections
- Body: {bit_pos}

GET /backend/{id}/circuit
- Get circuit visualization
```

### Teleportation

```
POST /teleporter
- Initialize teleporter
- Body: {bytes, sender, receiver, kind}

POST /teleporter/teleport
- Execute teleportation

GET /teleporter/data
- Get teleported data

DELETE /teleporter
- Reset teleporter state
```

## Usage

Basic example of teleporting a string:

```python
# Initialize teleportation
frame = QTVPFrame(data, password, 'Alice', 'Bob')

# Teleport header
sent_header = frame.teleport_header()

# Verify and teleport data
if decode_header(sent_header)[0] == password:
    sent_data = frame.teleport_data()
```

## Installation

```bash
pip install -r requirements.txt
```

For detailed examples, see single_qubit_teleport.ipynb.
