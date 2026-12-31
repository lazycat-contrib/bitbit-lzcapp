FROM scratch
LABEL org.opencontainers.image.title="Bitbit" \
      org.opencontainers.image.source="https://github.com/ca-x/bitbit-web" \
      org.opencontainers.image.licenses="LicenseRef-Bitbit" \
      org.opencontainers.image.revision="0c6496e0b49c9dfd7115dbc7cecd0f0a9fed6151" \
      org.opencontainers.image.version="0.1.7"
ADD --chown=10001:10001 rootfs.tar /
ENV BITBIT_DATA=/data BITBIT_LISTEN=0.0.0.0:8080
EXPOSE 8080
USER 10001:10001
HEALTHCHECK --interval=20s --timeout=5s --start-period=10s --retries=3 CMD ["/bitbit", "healthcheck"]
ENTRYPOINT ["/bitbit"]
CMD ["serve"]
