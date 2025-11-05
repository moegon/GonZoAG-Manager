# Observability Dashboard Usage Guide

This guide explains how to use the Admin UI observability dashboard for monitoring and debugging.

## Overview

The Admin UI provides a comprehensive observability dashboard that allows you to:

- Monitor service health and performance metrics
- Explore and analyze distributed traces
- Debug issues by examining trace timelines
- Track error rates and latency percentiles

## Accessing the Dashboard

1. Start the Dashboard API:
```bash
cd dashboard-api
uvicorn main:app --reload --host 0.0.0.0 --port 9000
```

2. Start the Admin UI:
```bash
cd admin-ui
npm run dev
```

3. Open http://localhost:5174 in your browser

## Monitoring Dashboard

The Monitoring Dashboard provides a high-level overview of your services.

### Key Metrics

- **Request Rate**: Requests per second
- **Error Rate**: Percentage of failed requests
- **P95 Latency**: 95th percentile latency in milliseconds
- **P99 Latency**: 99th percentile latency in milliseconds

### Using the Dashboard

1. **Select a Service**: Use the dropdown to select a service to monitor
2. **View Metrics**: The stat cards show real-time metrics for the selected service
3. **Latency Chart**: The line chart shows latency trends over time

### Interpreting Metrics

- **Request Rate**: Higher values indicate more traffic
- **Error Rate**: Should ideally be close to 0%
- **P95/P99 Latency**: Higher percentiles indicate slower requests
  - P95: 95% of requests are faster than this
  - P99: 99% of requests are faster than this

## Trace Explorer

The Trace Explorer allows you to search and filter traces.

### Search Filters

- **Service**: Filter by service name
- **Status**: Filter by trace status (OK, Error, or All)
- **Time Range**: Select a time window (15m, 1h, 6h, 24h)

### Trace List

The trace list shows:
- **Trace ID**: Unique identifier for the trace
- **Service**: Service that generated the trace
- **Duration**: Total trace duration
- **Status**: Success or error indicator
- **Spans**: Number of spans in the trace

### Viewing Trace Details

Click "View" on any trace to see:
- Full trace timeline
- Individual span details
- Tags and attributes
- Logs and events

## Trace Detail View

The Trace Detail View shows a hierarchical view of all spans in a trace.

### Span Information

Each span displays:
- **Operation Name**: The operation being performed
- **Duration**: How long the operation took
- **Start Time**: When the operation started
- **Tags**: Key-value pairs with additional context
- **Logs**: Events that occurred during the span

### Understanding the Timeline

- **Parent Spans**: Spans that contain other spans
- **Child Spans**: Spans nested within parent spans
- **Duration**: Visual representation of how long each span took
- **Error Indicators**: Red spans indicate errors

## Troubleshooting

### No Traces Appearing

1. **Check Jaeger**: Ensure Jaeger is running and accessible
2. **Check Service**: Verify the service is instrumented with OpenTelemetry
3. **Check Time Range**: Expand the time range to see older traces
4. **Check Dashboard API**: Verify the Dashboard API can connect to Jaeger

### Metrics Not Updating

1. **Refresh the Page**: Metrics update on page load
2. **Check Time Range**: Ensure the time range includes recent activity
3. **Verify Service**: Confirm the service is generating traces

### High Error Rates

1. **View Error Traces**: Use the Trace Explorer to filter by error status
2. **Examine Trace Details**: Click on error traces to see what went wrong
3. **Check Logs**: Look at span logs for error messages
4. **Check Tags**: Error tags often contain exception details

### High Latency

1. **Identify Slow Spans**: Look for spans with long durations in trace details
2. **Check Dependencies**: Slow external API calls or database queries
3. **Compare Percentiles**: P99 much higher than P95 indicates some very slow requests

## Best Practices

1. **Regular Monitoring**: Check the dashboard regularly to catch issues early
2. **Set Alerts**: Configure alerts for high error rates or latency (future feature)
3. **Trace Sampling**: For high-traffic services, consider sampling traces
4. **Contextual Tags**: Add meaningful tags to spans for better debugging
5. **Document Traces**: Document expected trace patterns for your services

## Advanced Features

### Custom Time Ranges

While the UI provides preset time ranges, you can modify the URL parameters to use custom ranges (requires API knowledge).

### Exporting Traces

Currently, traces can be viewed in the UI. Future versions may support exporting traces for analysis.

### Trace Comparison

Compare traces side-by-side (future feature) to identify differences between successful and failed requests.

## Integration with Other Tools

The Dashboard API provides a REST API that can be integrated with:

- **Alerting Systems**: Monitor metrics and trigger alerts
- **CI/CD Pipelines**: Include trace analysis in deployment checks
- **Dashboards**: Embed metrics in other monitoring dashboards

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review the [Developer Guide](./dev-guide.md)
3. Check Jaeger documentation for trace data format
4. Open an issue in the repository

