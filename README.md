# Quantum Teleportation VPN Protocol (QTVP)

A protocol implementation for secure data transmission using quantum teleportation principles.

## About
This repository hosts the project report and implementation code for the QTVP protocol. For more information click [here](https://github.com/hecker-go-brrr/QTVP/tree/main/QTVP_Report.pdf)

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

## Authors
This project is done as part of VIT Chennai's Engineering Physics Course, by team QuantumGateMasters.

1. HARISH KUMAR M V
2. ADARSH VARSHAN V N
3. RAGHAV ARAVIND
4. AKASH S
5. SUJAY KRISHNA R
6. ISHAN RAY CHAUHURI
7. S J ADVAITH

## License

#### Copyright © 2025 Team QuantumGateMasters<br>
#### This project is [GNU GPL-3.0](https://github.com/hecker-go-brrr/QTVP/tree/main/LICENSE) licensed.
