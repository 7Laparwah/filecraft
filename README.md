---
title: FileCraft
emoji: 📄
colorFrom: indigo
colorTo: green
sdk: docker
app_port: 7860
---

# FileCraft — All-in-One Document, Image, Finance & Business Suite

24 free tools including PDF to Excel (layout-exact), Excel to PDF, Image to PDF, PDF to JPG/PNG, Remove Background, Image & PDF Compressors, Merge/Split/Rotate/Protect PDF, Word↔PDF, Finance Calculators (SIP, Step-up SIP, EMI, Compound Interest, Retirement), and Business Tools (Invoice PDF Generator, Email Signature, QR Code Generator, Profit Margin, Discount Calculator).

## Run Locally
Double-click `start_docforge.bat` or run:
```powershell
.\.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8765
```

## Deploy for Free
- **Hugging Face Spaces (Docker SDK, Recommended — Always-On Free Tier)**: Create a new Space with **Docker** SDK and push/upload all project files (this `README.md` already includes the required Space config).
- **Render.com (Free Tier)**: Push to GitHub and connect repo as a Blueprint/Web Service (`render.yaml` + `Dockerfile` included).
