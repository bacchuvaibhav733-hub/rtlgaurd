# RTLGuard - reproducible container
# A slim Python image for headless analysis (no FPGA tools required).

FROM python:3.11-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# System dependencies for pyverilog and matplotlib
RUN apt-get update && apt-get install -y --no-install-recommends \
        build-essential \
        git \
        && rm -rf /var/lib/apt/lists/*

# Install Python dependencies first for better layer caching
COPY requirements.txt ./
RUN pip install -r requirements.txt

# Copy source
COPY rtlguard ./rtlguard
COPY scripts ./scripts
COPY configs ./configs
COPY data ./data
COPY README.md LICENSE ./

# Install the package
RUN pip install --no-deps -e .

# Default entrypoint shows help
ENTRYPOINT ["rtlguard"]
CMD ["--help"]
