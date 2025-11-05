import { useState, useEffect } from "react";
import { useParams } from "react-router-dom";
import {
  Box,
  Typography,
  Accordion,
  AccordionSummary,
  AccordionDetails,
  Chip,
  Snackbar,
  Alert,
  CircularProgress,
} from "@mui/material";
import ExpandMoreIcon from "@mui/icons-material/ExpandMore";
import { dashboardApi, Trace } from "../api/dashboardClient";

export default function TraceDetail() {
  const { traceId } = useParams<{ traceId: string }>();
  const [trace, setTrace] = useState<Trace | null>(null);
  const [loading, setLoading] = useState(true);
  const [snackbar, setSnackbar] = useState<{
    open: boolean;
    message: string;
    severity: "success" | "error" | "info";
  }>({ open: false, message: "", severity: "info" });

  useEffect(() => {
    if (traceId) {
      loadTrace();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [traceId]);

  const loadTrace = async () => {
    if (!traceId) return;

    setLoading(true);
    try {
      const data = await dashboardApi.getTrace(traceId);
      setTrace(data);
    } catch (error: unknown) {
      console.error("Failed to load trace:", error);
      const errorMessage =
        error instanceof Error ? error.message : "Failed to load trace";
      setSnackbar({
        open: true,
        message: errorMessage,
        severity: "error",
      });
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Box sx={{ display: "flex", justifyContent: "center", p: 3 }}>
        <CircularProgress />
      </Box>
    );
  }

  if (!trace) {
    return (
      <Box>
        <Typography variant="h6" color="error">
          Trace not found
        </Typography>
        <Typography variant="body2" color="textSecondary">
          The trace with ID {traceId} could not be loaded.
        </Typography>
      </Box>
    );
  }

  const formatDuration = (duration: number) => {
    if (duration < 1000) return `${duration}μs`;
    if (duration < 1000000) return `${(duration / 1000).toFixed(2)}ms`;
    return `${(duration / 1000000).toFixed(2)}s`;
  };

  const formatTimestamp = (timestamp: number) => {
    return new Date(timestamp / 1000).toLocaleString();
  };

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Trace Detail
      </Typography>
      <Typography variant="body2" sx={{ fontFamily: "monospace", mb: 2 }}>
        {trace.traceID}
      </Typography>

      <Box sx={{ mb: 2 }}>
        <Typography variant="h6" gutterBottom>
          Spans ({trace.spans?.length || 0})
        </Typography>
        {trace.spans?.map((span) => (
          <Accordion key={span.spanID}>
            <AccordionSummary expandIcon={<ExpandMoreIcon />}>
              <Box
                sx={{
                  display: "flex",
                  alignItems: "center",
                  gap: 2,
                  width: "100%",
                }}
              >
                <Typography>{span.operationName}</Typography>
                <Chip label={formatDuration(span.duration)} size="small" />
              </Box>
            </AccordionSummary>
            <AccordionDetails>
              <Box sx={{ display: "flex", flexDirection: "column", gap: 2 }}>
                <Typography variant="body2">
                  <strong>Start Time:</strong> {formatTimestamp(span.startTime)}
                </Typography>
                <Typography variant="body2">
                  <strong>Duration:</strong> {formatDuration(span.duration)}
                </Typography>
                {span.tags && span.tags.length > 0 && (
                  <Box>
                    <Typography variant="subtitle2" gutterBottom>
                      Tags:
                    </Typography>
                    {span.tags.map((tag, tagIndex) => (
                      <Chip
                        key={tagIndex}
                        label={`${tag.key}: ${tag.value}`}
                        size="small"
                        sx={{ mr: 1, mb: 1 }}
                      />
                    ))}
                  </Box>
                )}
              </Box>
            </AccordionDetails>
          </Accordion>
        ))}
      </Box>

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
