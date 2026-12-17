#!/bin/sh
# Builds the image, runs it, and checks it runs as non-root and serves the OpenAPI file.
set -eu
cd "$(dirname "$0")/.."

tag=presign-api-check:local
docker build -t "$tag" .
cid=$(docker run -d -p 5000:5000 \
  -e AWS_DEFAULT_REGION=us-east-1 \
  -e AWS_ACCESS_KEY_ID=dummy \
  -e AWS_SECRET_ACCESS_KEY=dummy \
  "$tag")
out=$(mktemp)
trap 'docker logs "$cid" || true; docker rm -f "$cid" >/dev/null; rm -f "$out"' EXIT

uid=$(docker exec "$cid" id -u)
echo "container uid: $uid"
if [ "$uid" = "0" ]; then
  echo "container runs as root" >&2
  exit 1
fi

ok=0
for _ in $(seq 1 30); do
  if curl -fsS http://localhost:5000/docs/openapi.yaml -o "$out"; then
    ok=1
    break
  fi
  sleep 1
done
if [ "$ok" != "1" ]; then
  echo "openapi.yaml was not served" >&2
  exit 1
fi
cmp "$out" docs/openapi.yaml
echo "ok: non-root and openapi.yaml served"
