FROM scratch
LABEL org.opencontainers.image.title="Bitbit" \
      org.opencontainers.image.source="https://github.com/ca-x/bitbit-web" \
      org.opencontainers.image.licenses="LicenseRef-Bitbit" \
      org.opencontainers.image.revision="2a746b5e1b1ca83e9cc4329a2c2be7d8736519df" \
      org.opencontainers.image.version="0.1.1"
ADD --chown=10001:10001 rootfs.tar /
ENV BITBIT_DATA=/data BITBIT_LISTEN=0.0.0.0:8080
EXPOSE 8080
USER 10001:10001
HEALTHCHECK --interval=20s --timeout=5s --start-period=10s --retries=3 CMD ["/bitbit", "healthcheck"]
ENTRYPOINT ["/bitbit"]
CMD ["serve"]
