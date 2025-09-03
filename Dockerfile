# Stage 2: Final Python Application
FROM python:3.13-slim

WORKDIR /app

# Install system dependencies needed for python packages
RUN apt-get update && apt-get install -y gcc && rm -rf /var/lib/apt/lists/*

# Copy Python dependency files
COPY Pipfile Pipfile.lock ./

# Install pipenv and Python dependencies system-wide
RUN pip install pipenv && pipenv install --system --deploy --dev

# Copy the application code (excluding frontend test/dev files)
COPY . .

# Create directory for the SQLite database
RUN mkdir -p /app/data

# Set environment variables
ENV PYTHONPATH=/app
ENV DATABASE_URL=sqlite:////app/data/todo.db

# Expose the application port
EXPOSE 8000

# Copy and set up the entrypoint script
COPY scripts/docker-entrypoint.sh /app/scripts/
RUN chmod +x /app/scripts/docker-entrypoint.sh

# Set the entrypoint
CMD ["/app/scripts/docker-entrypoint.sh"]
