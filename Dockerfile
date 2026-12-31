FROM --platform=$BUILDPLATFORM mcr.microsoft.com/dotnet/sdk:10.0 AS build
ARG TARGETARCH
WORKDIR /src
COPY . .
RUN case "$TARGETARCH" in \
      amd64) rid=linux-x64 ;; \
      arm64) rid=linux-arm64 ;; \
      *) echo "Unsupported architecture: $TARGETARCH" >&2; exit 1 ;; \
    esac && \
    dotnet publish BeatTogether.UnifiedServer/BeatTogether.UnifiedServer.csproj \
      -c Release -r "$rid" --self-contained true -o /tmp/out

FROM mcr.microsoft.com/dotnet/runtime-deps:10.0
WORKDIR /app
COPY --from=build /tmp/out /app
ENTRYPOINT ["/app/BeatTogether.UnifiedServer"]
