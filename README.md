# 🏦 Secure Digital Banking Platform

![CI](https://github.com/arshitchoubey18/secure-banking-platform/actions/workflows/ci.yml/badge.svg)

An end-to-end **DevOps project** that simulates a digital banking application using containerization, reverse proxy configuration, CI/CD automation, and real-time monitoring.

## 📌 Project Overview

This project demonstrates how a banking application can be developed, deployed, tested, and monitored using modern DevOps practices.

The application provides essential banking functionalities, including user authentication, account balance checking, fund transfers, and transaction history, with persistent database storage.

## 🏗️ Architecture

```mermaid
flowchart LR
    User[User Browser] --> Nginx[Nginx Reverse Proxy<br/>Port 8080]
    Nginx --> App[Banking Application<br/>Python Flask + Docker]
    App --> DB[(PostgreSQL Database<br/>Persistent Storage)]

    Prometheus[Prometheus<br/>Metrics Collection] --> App
    Grafana[Grafana<br/>Monitoring Dashboard] --> Prometheus

    GitHub[GitHub Push] --> Actions[GitHub Actions CI<br/>Build + Health Tests]
```

## ✨ Key Features

- Secure user authentication and login
- Account balance dashboard
- Fund transfers between users
- Transaction history stored in PostgreSQL
- Application health check endpoint (`/health`)
- Prometheus metrics endpoint (`/metrics`)
- Persistent data storage using Docker volumes
- Automated CI pipeline using GitHub Actions
- Application monitoring with Prometheus and Grafana
- Nginx reverse proxy for application access

## 🛠️ Technology Stack

| Category | Technologies |
|---|---|
| Application | Python, Flask |
| Database | PostgreSQL |
| Containerization | Docker, Docker Compose |
| Reverse Proxy | Nginx |
| CI/CD | GitHub Actions |
| Monitoring | Prometheus, Grafana |
| Version Control | Git, GitHub |

## 🐳 Services and Ports

| Service | Container Name | Port | Purpose |
|---|---|---|---|
| Nginx | banking-nginx | 8080 | Application entry point and reverse proxy |
| Banking App | banking-app | 5000 (internal) | Flask application |
| PostgreSQL | banking-db | 5432 | Database storage |
| Prometheus | banking-prometheus | 9090 | Metrics collection |
| Grafana | banking-grafana | 3000 | Monitoring dashboard |

## 🚀 Getting Started

### Prerequisites

Make sure the following tools are installed:

- Git
- Docker
- Docker Compose

### 1. Clone the Repository

```bash
git clone https://github.com/arshitchoubey18/secure-banking-platform.git

cd secure-banking-platform
```

### 2. Build and Start All Services

```bash
docker compose up --build
```

### 3. Access the Application

Once all containers are running, access the following services:

| URL | Purpose |
|---|---|
| http://localhost:8080 | Banking Application |
| http://localhost:9090 | Prometheus Dashboard |
| http://localhost:3000 | Grafana Dashboard |

### 4. Demo Login Credentials

```text
Username: arshit
Password: 1234
```

**Note:** These are demonstration credentials. Change the default password and never use hardcoded credentials in a production environment.

### 5. Stop All Services

```bash
docker compose down
```

To remove containers and associated named volumes:

```bash
docker compose down -v
```

**Warning:** The second command deletes data stored in associated named volumes, including persistent database data. Use it only when you intend to remove that data.

## 🔄 CI/CD Pipeline

The project uses **GitHub Actions** to automate the Continuous Integration (CI) process whenever code is pushed to the `main` branch.

The pipeline performs the following steps:

1. Checks out the latest source code.
2. Builds and starts the Docker containers.
3. Waits for the application to become available.
4. Tests the `/health` endpoint.
5. Validates the application home page.
6. Stops the running containers after testing.

This automated workflow helps identify application and deployment issues early in the development lifecycle.

## 📊 Monitoring and Observability

The project integrates Prometheus and Grafana to monitor application performance and request activity.

### Prometheus

- Collects application metrics through the `/metrics` endpoint.
- Scrapes metrics every 5 seconds.
- Tracks application request activity.

### Grafana

- Visualizes application metrics through monitoring dashboards.
- Displays request traffic across different endpoints, including:
  - `/`
  - `/login`
  - `/dashboard`
  - `/transfer`

## 📁 Project Structure

```text
secure-banking-platform/
│
├── app/
│   ├── app.py
│   └── requirements.txt
│
├── nginx/
│   └── default.conf
│
├── monitoring/
│   └── prometheus.yml
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── Dockerfile
├── docker-compose.yml
└── README.md
```

## 🎯 Key Learnings

Through this project, I gained practical experience in:

- Developing and containerizing Python applications using Docker.
- Managing multi-container applications with Docker Compose.
- Integrating PostgreSQL with persistent Docker volumes.
- Configuring Nginx as a reverse proxy.
- Building automated CI pipelines using GitHub Actions.
- Monitoring application performance using Prometheus and Grafana.
- Troubleshooting container and application failures using Docker logs.
- Understanding end-to-end DevOps workflows.

## 🔮 Future Improvements

Planned enhancements include:

- Deploying the application on AWS ECS.
- Implementing Infrastructure as Code using Terraform.
- Configuring HTTPS with SSL/TLS certificates.
- Managing application secrets through environment variables or a dedicated secrets manager.
- Implementing alerting for high error rates and application downtime.
- Adding automated application tests using Pytest.

## 👨‍💻 Author

**Arshit Choubey**

Cloud Operations Engineer | AWS | Linux | DevOps

- **GitHub:** [arshitchoubey18](https://github.com/arshitchoubey18)

---

⭐ If you find this project useful, feel free to explore the repository and share your feedback.