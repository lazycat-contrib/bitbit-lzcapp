FROM scratch
LABEL org.opencontainers.image.title="Bitbit" \
      org.opencontainers.image.source="https://github.com/ca-x/bitbit-web" \
      org.opencontainers.image.licenses="LicenseRef-Bitbit" \
      org.opencontainers.image.revision="ac05be16305be6ff9f108cd23f1dbbd1f8432843" \
      org.opencontainers.image.version="0.1.3"
ADD --chown=10001:10001 rootfs.tar /
ENV BITBIT_DATA=/data BITBIT_LISTEN=0.0.0.0:8080
EXPOSE 8080
USER 10001:10001
HEALTHCHECK --interval=20s --timeout=5s --start-period=10s --retries=3 CMD ["/bitbit", "healthcheck"]
ENTRYPOINT ["/bitbit"]
CMD ["serve"]
