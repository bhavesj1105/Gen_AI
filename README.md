# VisaGuard

A comprehensive visa application management and tracking system.

## Project Structure

```
visaguard/
 ├── backend/       - Python/FastAPI backend application
 ├── frontend/      - React frontend application
 ├── infra/         - Infrastructure and deployment configs
 ├── docs/          - Project documentation
 └── README.md      - This file
```

## Getting Started

### Prerequisites

- Docker and Docker Compose
- Python 3.11+
- Node.js 18+

### Local Development

1. Clone the repository
2. Start the services:
   ```bash
   cd infra
   docker-compose up -d
   ```

3. Access the application:
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:8000
   - API Docs: http://localhost:8000/docs

## Documentation

See the [docs/](docs/) directory for detailed documentation.

## License

TBD
