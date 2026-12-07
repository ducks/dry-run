FROM debian:bookworm-slim AS builder
RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl python3 make && rm -rf /var/lib/apt/lists/*
ARG TARGETARCH
RUN case "$TARGETARCH" in \
      amd64) ZOLA_ARCH=x86_64; ZOLA_HASH=8f5132b3522412d04e395e0b25f6d68613ad272a873e54a2b3ebf664873024a4 ;; \
      *) echo 'Docker build currently supports linux/amd64; use Nix for other architectures.' >&2; exit 1 ;; \
    esac && \
    curl -fL "https://github.com/getzola/zola/releases/download/v0.23.6/zola-v0.23.6-${ZOLA_ARCH}-unknown-linux-gnu.tar.gz" -o /tmp/zola.tar.gz && \
    echo "$ZOLA_HASH  /tmp/zola.tar.gz" | sha256sum -c - && \
    tar -xzf /tmp/zola.tar.gz -C /usr/local/bin zola
WORKDIR /build
COPY . .
RUN make check

FROM caddy:2-alpine
COPY deploy/Caddyfile.container /etc/caddy/Caddyfile
COPY --from=builder /build/public /srv
USER 10001:10001
EXPOSE 8080
