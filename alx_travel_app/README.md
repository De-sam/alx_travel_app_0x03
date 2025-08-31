# alx_travel_app_0x03 — Milestone 5: Background Email with Celery + RabbitMQ

This project configures **Celery** with **RabbitMQ** as the message broker to send booking confirmation emails **asynchronously** when a booking is created.

## Quick Start

### 1) Requirements
- Python 3.10+
- Docker (for RabbitMQ) or a local RabbitMQ
- Django & Celery installed

### 2) Install Python deps
```bash
pip install -r requirements.txt
# or:
pip install "celery>=5.3,<6" djangorestframework django
