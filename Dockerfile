# Base image
FROM python:3.11-slim

# Environment configuration
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV TORCH_HOME=/opt/torch

# Working directory
WORKDIR /app

# Copy requirements
COPY requirements.txt .

# Install PyTorch and Torchvision CPU
RUN pip install --no-cache-dir \
    torch torchvision \
    --index-url https://download.pytorch.org/whl/cpu \
    --extra-index-url https://pypi.org/simple

# Install application dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Download pretrained MobileNetV2
RUN python -c "from torchvision.models import mobilenet_v2, MobileNet_V2_Weights; mobilenet_v2(weights=MobileNet_V2_Weights.DEFAULT)"

# Copy application
COPY app/ ./app/

# Expose API port
EXPOSE 8000

# Run FastAPI
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
