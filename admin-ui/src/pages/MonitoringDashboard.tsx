import { useState, useEffect } from "react";
import {
  Box,
  Grid,
  Card,
  CardContent,
  Typography,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  SelectChangeEvent,
  Snackbar,
  Alert,
  CircularProgress,
} from "@mui/material";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer,
} from "recharts";
import { dashboardApi, MetricsSummary } from "../api/dashboardClient";

export default function MonitoringDashboard() {
  const [services, setServices] = useState<string[]>([]);
  const [selectedService, setSelectedService] = useState<string>("");
  const [metrics, setMetrics] = useState<MetricsSummary | null>(null);
  const [latencyData, setLatencyData] = useState<
    Array<{ name: string; latency: number }>
  >([]);
  const [loading, setLoading] = useState(false);
  const [snackbar, setSnackbar] = useState<{
    open: boolean;
    message: string;
    severity: "success" | "error" | "info";
  }>({ open: false, message: "", severity: "info" });

  useEffect(() => {
    loadServices();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    if (selectedService) {
      loadMetrics();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedService]);

  const loadServices = async () => {
    try {
      const data = await dashboardApi.getServices();
      setServices(data);
      if (data.length > 0 && !selectedService) {
        setSelectedService(data[0]);
      }
    } catch (error: unknown) {
      console.error("Failed to load services:", error);
      const errorMessage =
        error instanceof Error ? error.message : "Failed to load services";
      setSnackbar({
        open: true,
        message: errorMessage,
        severity: "error",
      });
    }
  };

  const loadMetrics = async () => {
    if (!selectedService) return;

    setLoading(true);
    try {
      const summary = await dashboardApi.getMetricsSummary({
        service: selectedService,
        lookback: "1h",
      });
      setMetrics(summary);

      // Load traces for latency chart
      const traces = await dashboardApi.searchTraces({
        service: selectedService,
        lookback: "1h",
        limit: 100,
      });

      // Transform traces into chart data
      const chartData = traces.slice(0, 20).map((trace, index) => {
        const duration = trace.spans?.[0]?.duration || 0;
        return {
          name: `Trace ${index + 1}`,
          latency: duration / 1000, // Convert to ms
        };
      });
      setLatencyData(chartData);
    } catch (error: unknown) {
      console.error("Failed to load metrics:", error);
      const errorMessage =
        error instanceof Error ? error.message : "Failed to load metrics";
      setSnackbar({
        open: true,
        message: errorMessage,
        severity: "error",
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Monitoring Dashboard
      </Typography>

      <FormControl fullWidth sx={{ mb: 3, maxWidth: 300 }}>
        <InputLabel>Service</InputLabel>
        <Select
          value={selectedService}
          label="Service"
          onChange={(e: SelectChangeEvent<string>) =>
            setSelectedService(e.target.value)
          }
        >
          {services.map((service: string) => (
            <MenuItem key={service} value={service}>
              {service}
            </MenuItem>
          ))}
        </Select>
      </FormControl>

      {loading && (
        <Box sx={{ display: "flex", justifyContent: "center", p: 3 }}>
          <CircularProgress />
        </Box>
      )}

      <Grid container spacing={3}>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Request Rate
              </Typography>
              <Typography variant="h4">
                {loading ? (
                  <CircularProgress size={24} />
                ) : (
                  `${metrics?.request_rate.toFixed(2) || "0.00"} req/s`
                )}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                Error Rate
              </Typography>
              <Typography variant="h4">
                {metrics?.error_rate.toFixed(2) || "0.00"}%
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                P95 Latency
              </Typography>
              <Typography variant="h4">
                {metrics?.p95_latency_ms.toFixed(2) || "0.00"} ms
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12} sm={6} md={3}>
          <Card>
            <CardContent>
              <Typography color="textSecondary" gutterBottom>
                P99 Latency
              </Typography>
              <Typography variant="h4">
                {metrics?.p99_latency_ms.toFixed(2) || "0.00"} ms
              </Typography>
            </CardContent>
          </Card>
        </Grid>
        <Grid item xs={12}>
          <Card>
            <CardContent>
              <Typography variant="h6" gutterBottom>
                Latency Over Time
              </Typography>
              <ResponsiveContainer width="100%" height={300}>
                <LineChart data={latencyData}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="name" />
                  <YAxis />
                  <Tooltip />
                  <Legend />
                  <Line
                    type="monotone"
                    dataKey="latency"
                    stroke="#8884d8"
                    name="Latency (ms)"
                  />
                </LineChart>
              </ResponsiveContainer>
            </CardContent>
          </Card>
        </Grid>
      </Grid>

      <Snackbar
        open={snackbar.open}
        autoHideDuration={6000}
        onClose={() => setSnackbar({ ...snackbar, open: false })}
        anchorOrigin={{ vertical: "bottom", horizontal: "right" }}
      >
        <Alert
          onClose={() => setSnackbar({ ...snackbar, open: false })}
          severity={snackbar.severity}
          sx={{ width: "100%" }}
        >
          {snackbar.message}
        </Alert>
      </Snackbar>
    </Box>
  );
}
