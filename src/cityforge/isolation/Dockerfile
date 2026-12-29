ARG UV_IMAGE
ARG PYTHON_IMAGE
FROM ${UV_IMAGE} AS uv
FROM ${PYTHON_IMAGE} AS build
COPY --from=uv /uv /usr/local/bin/uv
WORKDIR /opt/app
COPY pyproject.toml uv.lock ./
COPY src src
RUN uv sync --locked --no-dev --no-editable --no-python-downloads

FROM ${PYTHON_IMAGE}
COPY --from=build /opt/app/.venv /opt/app/.venv
USER 65532:65532
