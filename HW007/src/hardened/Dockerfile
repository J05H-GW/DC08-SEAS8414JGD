FROM python:3.13-alpine

# Set working directory
WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN pip install ping3
RUN pip install --upgrade pip


# Copy application code
COPY . .

# Create a non-root user
#RUN useradd -m appuser
RUN adduser --disabled-password appuser
#USER appuser


# Switch to the non-root user
USER appuser

# Add a healthcheck to verify the app is responsive
#HEALTHCHECK CMD curl --fail http://localhost:5000/ || exit 1
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
  CMD curl -f http://localhost:5000/health || exit 1



# Run the application
CMD ["python", "app.py"]
