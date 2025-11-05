import { useState, useEffect } from "react";
import {
  Box,
  Typography,
  Button,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  Chip,
  SelectChangeEvent,
  Snackbar,
  Alert,
  CircularProgress,
} from "@mui/material";
import { useNavigate } from "react-router-dom";
import { dashboardApi, Trace } from "../api/dashboardClient";

export default function TraceExplorer() {
  const navigate = useNavigate();
  const [services, setServices] = useState<string[]>([]);
  const [selectedService, setSelectedService] = useState<string>("");
  const [status, setStatus] = useState<string>("");
  const [lookback, setLookback] = useState<string>("1h");
  const [traces, setTraces] = useState<Trace[]>([]);
  const [loading, setLoading] = useState(false);
  const [snackbar, setSnackbar] = useState<{
    open: boolean;
    message: string;
    severity: "success" | "error" | "info";
  }>({ open: false, message: "", severity: "info" });

  useEffect(() => {
    loadServices();
  }, []);

  const loadServices = async () => {
    try {
      const data = await dashboardApi.getServices();
      setServices(data);
      if (data.length > 0) {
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

  const searchTraces = async () => {
    if (!selectedService) return;

    setLoading(true);
    try {
      const tags = status
        ? `error=${status === "error" ? "true" : "false"}`
        : undefined;
      const data = await dashboardApi.searchTraces({
        service: selectedService,
        lookback,
        limit: 50,
        tags,
      });
      setTraces(data);
      if (data.length === 0) {
        setSnackbar({
          open: true,
          message: "No traces found for the selected criteria",
          severity: "info",
        });
      }
    } catch (error: unknown) {
      console.error("Failed to search traces:", error);
      const errorMessage =
        error instanceof Error ? error.message : "Failed to search traces";
      setSnackbar({
        open: true,
        message: errorMessage,
        severity: "error",
      });
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (selectedService) {
      searchTraces();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedService, lookback, status]);

  const formatDuration = (duration: number) => {
    if (duration < 1000) return `${duration}μs`;
    if (duration < 1000000) return `${(duration / 1000).toFixed(2)}ms`;
    return `${(duration / 1000000).toFixed(2)}s`;
  };

  const getTraceStatus = (trace: Trace): "error" | "ok" => {
    const hasError = trace.spans?.some((span) =>
      span.tags?.some(
        (tag) =>
          tag.key === "error" &&
          (tag.value === "true" || tag.value === 1 || tag.value === "1"),
      ),
    );
    return hasError ? "error" : "ok";
  };

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Trace Explorer
      </Typography>

      <Box sx={{ mb: 3, display: "flex", gap: 2, flexWrap: "wrap" }}>
        <FormControl sx={{ minWidth: 200 }}>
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

        <FormControl sx={{ minWidth: 150 }}>
          <InputLabel>Status</InputLabel>
          <Select
            value={status}
            label="Status"
            onChange={(e: SelectChangeEvent<string>) =>
              setStatus(e.target.value)
            }
          >
            <MenuItem value="">All</MenuItem>
            <MenuItem value="ok">OK</MenuItem>
            <MenuItem value="error">Error</MenuItem>
          </Select>
        </FormControl>

        <FormControl sx={{ minWidth: 150 }}>
          <InputLabel>Time Range</InputLabel>
          <Select
            value={lookback}
            label="Time Range"
            onChange={(e: SelectChangeEvent<string>) =>
              setLookback(e.target.value)
            }
          >
            <MenuItem value="15m">Last 15 minutes</MenuItem>
            <MenuItem value="1h">Last hour</MenuItem>
            <MenuItem value="6h">Last 6 hours</MenuItem>
            <MenuItem value="24h">Last 24 hours</MenuItem>
          </Select>
        </FormControl>

        <Button variant="contained" onClick={searchTraces} disabled={loading}>
          {loading ? <CircularProgress size={20} /> : "Search"}
        </Button>
      </Box>

      {loading && traces.length === 0 && (
        <Box sx={{ display: "flex", justifyContent: "center", p: 3 }}>
          <CircularProgress />
        </Box>
      )}

      {!loading && traces.length === 0 && selectedService && (
        <Box sx={{ p: 3, textAlign: "center" }}>
          <Typography variant="body2" color="textSecondary">
            No traces found. Try adjusting your filters or time range.
          </Typography>
        </Box>
      )}

      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Trace ID</TableCell>
              <TableCell>Service</TableCell>
              <TableCell>Duration</TableCell>
              <TableCell>Status</TableCell>
              <TableCell>Spans</TableCell>
              <TableCell>Actions</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {traces.map((trace: Trace) => {
              const duration = trace.spans?.[0]?.duration || 0;
              const status = getTraceStatus(trace);
              return (
                <TableRow key={trace.traceID}>
                  <TableCell>
                    <Typography
                      variant="body2"
                      sx={{ fontFamily: "monospace" }}
                    >
                      {trace.traceID.slice(0, 16)}...
                    </Typography>
                  </TableCell>
                  <TableCell>
                    {trace.processes?.[Object.keys(trace.processes || {})[0]]
                      ?.serviceName || "N/A"}
                  </TableCell>
                  <TableCell>{formatDuration(duration)}</TableCell>
                  <TableCell>
                    <Chip
                      label={status}
                      color={status === "error" ? "error" : "success"}
                      size="small"
                    />
                  </TableCell>
                  <TableCell>{trace.spans?.length || 0}</TableCell>
                  <TableCell>
                    <Button
                      size="small"
                      onClick={() => navigate(`/traces/${trace.traceID}`)}
                    >
                      View
                    </Button>
                  </TableCell>
                </TableRow>
              );
            })}
          </TableBody>
        </Table>
      </TableContainer>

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
