# Dockerfile for the Wisecow application (bash app serving on port 4499).
#
# Build:  docker build -t wisecow:latest .
# Run:    docker run --rm -p 4499:4499 wisecow:latest
# Then open http://localhost:4499 in a browser.

# Start from a small, official Debian base image. "bookworm-slim" keeps
# the image tiny (~75 MB) compared to a full Ubuntu image.
FROM debian:bookworm-slim

# Install only what the app needs:
#   fortune-mod + fortunes : random quotes
#   cowsay                 : ASCII cow that "speaks" the quote
#   netcat-openbsd         : provides `nc`, used as the TCP listener
#   bash                   : the app is a bash script
# --no-install-recommends avoids extra packages; we delete the apt
# package lists afterwards so they don't bloat the final image.
RUN apt-get update \
 && apt-get install -y --no-install-recommends \
      bash fortune-mod fortunes cowsay netcat-openbsd \
 && rm -rf /var/lib/apt/lists/*

# Create a non-root user. Running containers as root is a security risk:
# if the app is compromised, the attacker gets root inside the container.
RUN useradd --create-home --shell /bin/bash wisecow

# All app files live in /app inside the image.
WORKDIR /app

# Copy the application source from the app/ folder of this repo.
# (Swap app/ contents for the original accuknox/wisecow source if you
# have access to it - see README. The entrypoint contract stays the same.)
COPY app/ /app/

# Make the script executable and give ownership to the non-root user.
RUN chmod +x /app/wisecow.sh && chown -R wisecow:wisecow /app

# Switch to the non-root user for everything that follows.
USER wisecow

# Document that the container listens on port 4499.
# (EXPOSE is documentation; you still publish it with -p or a Service.)
EXPOSE 4499

# Health check: Docker/Kubernetes can tell if the app is actually
# answering, not just running. We open a TCP connection with bash's
# built-in /dev/tcp - no extra tools like curl needed in the image.
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD bash -c 'exec 3<>/dev/tcp/127.0.0.1/4499' || exit 1

# Run the app. Exec form (JSON array) so bash is PID 1 and receives
# stop signals (SIGTERM) directly from Docker/Kubernetes.
CMD ["bash", "/app/wisecow.sh"]
