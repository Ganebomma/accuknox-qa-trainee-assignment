FROM ubuntu:22.04
ENV DEBIAN_FRONTEND=noninteractive
RUN apt-get update && apt-get install -y --no-install-recommends \
      fortune-mod cowsay netcat-openbsd curl \
    && rm -rf /var/lib/apt/lists/* \
    && useradd -m -u 10001 wisecow
WORKDIR /app
COPY wisecow.sh /app/wisecow.sh
RUN chmod +x /app/wisecow.sh && chown -R wisecow:wisecow /app
USER wisecow
EXPOSE 4499
HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
  CMD curl -fsS http://127.0.0.1:4499/ || exit 1
CMD ["/app/wisecow.sh"]
