# Mainframe as a Container

MVS 3.8J × Hercules × Docker × MCP

```
AI Agent
   │ MCP
   ▼
MVS MCP Server
   │
   ├── Dataset (read/write)
   ├── Job/JCL (submit/status)
   └── Console (3270/web)
       │
       ▼
   MVS 3.8J
       │
    Hercules
       │
   System/370
```

## What

A Dockerized IBM mainframe environment running MVS 3.8J on Hercules, with an MCP server that lets AI agents interact with COBOL programs, JCL jobs, and datasets.

## Quick Start

```bash
docker compose up -d
```

Then:
- **3270 terminal**: `telnet localhost 3270` or use x3270
- **Web console**: http://localhost:8038
- **MCP server**: `localhost:3000`

## Ports

| Port | Service |
|------|---------|
| 3270 | TN3270 terminal |
| 8038 | Hercules web console |
| 3000 | MCP server (SSE) |

## MCP Tools

| Tool | Description |
|------|-------------|
| `mvs_connect` | Connect to MVS via TN3270 |
| `mvs_send_command` | Send a command to MVS |
| `mvs_read_screen` | Read current 3270 screen |
| `mvs_submit_jcl` | Submit JCL job |
| `mvs_list_datasets` | List datasets by pattern |
| `mvs_read_dataset` | Read a dataset |
| `mvs_write_dataset` | Write to a dataset |
| `mvs_web_console` | Get web console URL |

## COBOL Example

```
IDENTIFICATION DIVISION.
PROGRAM-ID. HELLO.

PROCEDURE DIVISION.
    DISPLAY 'HELLO FROM MVS 3.8J'.
    STOP RUN.
```

## Architecture

```
Windows 11
  └─ WSL2 / Ubuntu
     └─ Docker
        ├─ tk4-hercules (MVS 3.8J)
        └─ mvs-mcp (MCP Server)
```

## License

MIT
