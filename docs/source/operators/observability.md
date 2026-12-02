# Observability

## Prometheus metrics

Enterprise Gateway serves Prometheus metrics at `/metrics`, relative to `base_url`. The endpoint exports the Prometheus
registry for the gateway process, including metrics Jupyter Server.

See [Configuring security](config-security.md#prometheus-metrics) for the setting that allows unauthenticated scrapes.

### Available application metrics

- **`http_request_duration_seconds`** (histogram): duration of HTTP requests in seconds. Labels: `method`, `handler`
  (the fully qualified handler class name) and `status_code`. Registered by Jupyter Server.
- **`kernel_currently_running_total`** (gauge): number of running kernels, labelled by `type` (kernel name).
  Registered by Jupyter Server.
- **`enterprise_gateway_kernel_start_duration_seconds`** (histogram): kernel startup duration in seconds.
  Labels: `kernel_name` and `outcome` (`success` or `failure`).
- **`enterprise_gateway_kernel_shutdown_duration_seconds`** (histogram): kernel shutdown duration in seconds.
  Labels: `kernel_name` and `outcome` (`success` or `failure`).
- **`terminal_currently_running_total`** (gauge): number of running terminals. Registered by Jupyter Server, but
  Enterprise Gateway does not serve terminals, so this remains zero.

Note: A kernel restart is recorded as a shutdown followed by a start.

### Python runtime and process metrics

The Prometheus Python client automatically exports runtime and process metrics. See its
[collector documentation](https://prometheus.github.io/client_python/collector/) for the available metrics, labels
and platform requirements.
