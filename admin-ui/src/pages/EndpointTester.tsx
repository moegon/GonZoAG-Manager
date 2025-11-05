import { useState } from "react";
import React from "react";
import {
  Box,
  Typography,
  TextField,
  Button,
  Paper,
  Select,
  MenuItem,
  FormControl,
  InputLabel,
  SelectChangeEvent,
  Snackbar,
  Alert,
  CircularProgress,
} from "@mui/material";
import { backendApi } from "../api/backendClient";

export default function EndpointTester() {
  const [endpoint, setEndpoint] = useState("");
  const [method, setMethod] = useState("GET");
  const [body, setBody] = useState("");
  const [response, setResponse] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [snackbar, setSnackbar] = useState<{
    open: boolean;
    message: string;
    severity: "success" | "error" | "info";
  }>({ open: false, message: "", severity: "info" });

  const handleTest = async () => {
    if (!endpoint) {
      setSnackbar({
        open: true,
        message: "Please enter an endpoint",
        severity: "error",
      });
      return;
    }

    setLoading(true);
    setResponse(null);
    try {
      let result;
      if (endpoint === "search/model") {
        const params = new URLSearchParams(body);
        result = await backendApi.searchModel(params.get("q") || "");
      } else {
        result = { error: "Endpoint not implemented in tester" };
        setSnackbar({
          open: true,
          message: "Endpoint not implemented in tester",
          severity: "warning",
        });
      }
      setResponse(JSON.stringify(result, null, 2));
      setSnackbar({
        open: true,
        message: "Request completed successfully",
        severity: "success",
      });
    } catch (error: unknown) {
      const errorMessage =
        error instanceof Error ? error.message : "Unknown error";
      setResponse(JSON.stringify({ error: errorMessage }, null, 2));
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
        Endpoint Tester
      </Typography>
      <Typography variant="body2" color="textSecondary" gutterBottom>
        Test backend API endpoints manually
      </Typography>

      <Box sx={{ mt: 3, display: "flex", flexDirection: "column", gap: 2 }}>
        <FormControl>
          <InputLabel>Method</InputLabel>
          <Select
            value={method}
            label="Method"
            onChange={(e: SelectChangeEvent<string>) =>
              setMethod(e.target.value)
            }
          >
            <MenuItem value="GET">GET</MenuItem>
            <MenuItem value="POST">POST</MenuItem>
          </Select>
        </FormControl>

        <TextField
          label="Endpoint"
          value={endpoint}
          onChange={(e: React.ChangeEvent<HTMLInputElement>) =>
            setEndpoint(e.target.value)
          }
          placeholder="e.g., search/model"
        />

        {method === "POST" && (
          <TextField
            label="Request Body (JSON)"
            value={body}
            onChange={(e: React.ChangeEvent<HTMLInputElement>) =>
              setBody(e.target.value)
            }
            multiline
            rows={4}
          />
        )}

        {method === "GET" && (
          <TextField
            label="Query Parameters"
            value={body}
            onChange={(e: React.ChangeEvent<HTMLInputElement>) =>
              setBody(e.target.value)
            }
            placeholder="e.g., q=test"
          />
        )}

        <Button
          variant="contained"
          onClick={handleTest}
          disabled={loading}
          startIcon={loading ? <CircularProgress size={20} /> : null}
        >
          {loading ? "Sending..." : "Send Request"}
        </Button>

        {response && (
          <Paper sx={{ p: 2 }}>
            <Typography variant="h6" gutterBottom>
              Response:
            </Typography>
            <Typography
              component="pre"
              sx={{
                fontFamily: "monospace",
                fontSize: "0.875rem",
                whiteSpace: "pre-wrap",
                wordBreak: "break-word",
              }}
            >
              {response}
            </Typography>
          </Paper>
        )}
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
