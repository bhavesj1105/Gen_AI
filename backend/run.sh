#!/bin/bash
# Backend development server startup script

uvicorn app.main:app --reload --port 8000
