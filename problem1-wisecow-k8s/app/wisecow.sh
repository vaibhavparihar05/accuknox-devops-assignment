#!/usr/bin/env bash
# wisecow.sh - tiny "wise cow" web server.
#
# What it does: listens on TCP port 4499. Every time a browser connects,
# it replies with a small HTML page containing a random fortune spoken
# by an ASCII cow (fortune + cowsay).
#
# NOTE ON SOURCE: the original app lives at github.com/accuknox/wisecow.
# At build time that repository was not publicly reachable (HTTP 404),
# so this file is a minimal, behaviour-compatible stand-in written for
# this assignment. To use the original source instead, replace the
# contents of this app/ folder with the cloned repository (see README,
# "Using the original Wisecow source") - the Dockerfile, Kubernetes
# manifests and CI/CD pipeline do not need any change, because the
# contract is the same: a bash script named wisecow.sh serving on 4499.

set -u

PORT="${PORT:-4499}"

echo "wisecow listening on port ${PORT} ..."

# Loop forever: handle one connection, then wait for the next.
while true; do
  # Build the page body: a fortune, spoken by the cow.
  # If fortune/cowsay are missing for some reason, fall back gracefully.
  if command -v fortune >/dev/null 2>&1 && command -v cowsay >/dev/null 2>&1; then
    BODY="$(fortune | cowsay)"
  else
    BODY="The wise cow says: install fortune and cowsay!"
  fi

  # A minimal HTTP/1.1 response. Content-Length must match the body size,
  # otherwise browsers hang waiting for more data.
  PAGE="<html><head><title>Wisecow</title></head><body><pre>${BODY}</pre></body></html>"
  LENGTH="${#PAGE}"

  # nc (netcat) listens for one connection (-l), then we pipe the
  # response into it. -q 0 closes the connection right after sending.
  printf 'HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nContent-Length: %s\r\nConnection: close\r\n\r\n%s' \
    "${LENGTH}" "${PAGE}" | nc -l -p "${PORT}" -q 0 >/dev/null 2>&1 || sleep 1
done
