import { useState, useEffect, useRef } from "react";
import {
  Box,
  Typography,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  Button,
  Chip,
  CircularProgress,
  Alert,
  Snackbar,
} from "@mui/material";
import { backendApi } from "../api/backendClient";

interface Model {
  id: number;
  model_name: string;
  last_synced: string | null;
  sync_status: "not_synced" | "syncing" | "synced" | "failed";
  sync_progress?: {
    nodes_processed: number;
    nodes_total: number;
    current_node: string;
    level: number;
    level_progress?: number;
    level_total?: number;
    completed?: boolean;
  };
  stats?: {
    nodes_count: number;
    diagrams_count: number;
  };
}

export default function ModelSyncManagement() {
  const [models, setModels] = useState<Model[]>([]);
  const [loading, setLoading] = useState(true);
  const [syncingModels, setSyncingModels] = useState<Set<number>>(new Set());
  const [snackbar, setSnackbar] = useState<{
    open: boolean;
    message: string;
    severity: "success" | "error" | "info";
  }>({ open: false, message: "", severity: "info" });
  const pollingIntervals = useRef<Map<number, NodeJS.Timeout>>(new Map());

  const loadModels = async () => {
    try {
      setLoading(true);
      const response = await backendApi.getModels();
      // Transform paginated response to model array
      const modelsData = response.items || response || [];
      const transformedModels: Model[] = modelsData.map((item: any) => ({
        id: item.id,
        model_name: item.model_name,
        last_synced: item.last_synced,
        sync_status: item.sync_status || "not_synced",
        sync_progress: item.sync_progress,
        stats: item.stats,
      }));
      setModels(transformedModels);
    } catch (error: unknown) {
      console.error("Failed to load models:", error);
      const errorMessage =
        error instanceof Error ? error.message : "Failed to load models";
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
    loadModels();
    // Cleanup polling intervals on unmount
    return () => {
      pollingIntervals.current.forEach((interval) => clearInterval(interval));
      pollingIntervals.current.clear();
    };
  }, []);

  const startStatusPolling = (modelId: number) => {
    // Clear any existing interval for this model
    const existingInterval = pollingIntervals.current.get(modelId);
    if (existingInterval) {
      clearInterval(existingInterval);
    }

    // Add to syncing set
    setSyncingModels((prev) => new Set(prev).add(modelId));

    // Poll status every 2 seconds
    const interval = setInterval(async () => {
      try {
        const status = await backendApi.getSyncStatus(modelId);
        
        // Update model in state
        setModels((prevModels) =>
          prevModels.map((model) =>
            model.id === modelId
              ? {
                  ...model,
                  sync_status: status.sync_status,
                  last_synced: status.last_synced,
                  sync_progress: status.sync_progress,
                  stats: status.stats,
                }
              : model
          )
        );

        // Stop polling if sync is complete or failed
        if (status.sync_status === "synced" || status.sync_status === "failed") {
          clearInterval(interval);
          pollingIntervals.current.delete(modelId);
          setSyncingModels((prev) => {
            const next = new Set(prev);
            next.delete(modelId);
            return next;
          });

          // Show success/error message
          if (status.sync_status === "synced") {
            setSnackbar({
              open: true,
              message: `Sync completed for ${status.model_name}`,
              severity: "success",
            });
          } else {
            setSnackbar({
              open: true,
              message: `Sync failed for ${status.model_name}`,
              severity: "error",
            });
          }
        }
      } catch (error: unknown) {
        console.error(`Failed to poll status for model ${modelId}:`, error);
        // Continue polling on error
      }
    }, 2000);

    pollingIntervals.current.set(modelId, interval);
  };

  const handleSync = async (modelId: number) => {
    try {
      // Check if already syncing
      const model = models.find((m) => m.id === modelId);
      if (model?.sync_status === "syncing") {
        setSnackbar({
          open: true,
          message: "Sync already in progress for this model",
          severity: "info",
        });
        return;
      }

      await backendApi.syncModel(modelId);
      
      // Start polling for status updates
      startStatusPolling(modelId);
      
      // Refresh models list
      await loadModels();
      
      setSnackbar({
        open: true,
        message: "Sync started successfully",
        severity: "success",
      });
    } catch (error: unknown) {
      console.error("Failed to sync model:", error);
      const errorMessage =
        error instanceof Error ? error.message : "Failed to start sync";
      setSnackbar({
        open: true,
        message: errorMessage,
        severity: "error",
      });
    }
  };

  const handleCloseSnackbar = () => {
    setSnackbar({ ...snackbar, open: false });
  };

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Model Sync Management
      </Typography>
      <Typography variant="body2" color="textSecondary" gutterBottom>
        Manage offline sync for equipment models
      </Typography>

      <TableContainer component={Paper} sx={{ mt: 3 }}>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Model Name</TableCell>
              <TableCell>Last Synced</TableCell>
              <TableCell>Status</TableCell>
              <TableCell>Actions</TableCell>
            </TableRow>
          </TableHead>
          <TableBody>
            {loading ? (
              <TableRow>
                <TableCell colSpan={4} align="center">
                  Loading...
                </TableCell>
              </TableRow>
            ) : models.length === 0 ? (
              <TableRow>
                <TableCell colSpan={4} align="center">
                  No models found. Search for models first.
                </TableCell>
              </TableRow>
            ) : (
              models.map((model) => (
                <TableRow key={model.id}>
                  <TableCell>{model.model_name}</TableCell>
                  <TableCell>
                    {model.last_synced
                      ? new Date(model.last_synced).toLocaleString()
                      : "Never"}
                  </TableCell>
                  <TableCell>
                    <Box sx={{ display: "flex", alignItems: "center", gap: 1 }}>
                      <Chip
                        label={model.sync_status}
                        color={
                          model.sync_status === "synced"
                            ? "success"
                            : model.sync_status === "syncing"
                              ? "warning"
                              : model.sync_status === "failed"
                                ? "error"
                                : "default"
                        }
                        size="small"
                      />
                      {model.sync_status === "syncing" && (
                        <CircularProgress size={16} />
                      )}
                    </Box>
                  </TableCell>
                  <TableCell>
                    <Box sx={{ display: "flex", gap: 1, alignItems: "center" }}>
                      <Button
                        size="small"
                        variant="contained"
                        onClick={() => handleSync(model.id)}
                        disabled={model.sync_status === "syncing"}
                      >
                        {model.sync_status === "syncing" ? "Syncing..." : "Start Sync"}
                      </Button>
                      {model.sync_status === "syncing" && model.sync_progress && (
                        <Typography variant="caption" color="textSecondary">
                          {model.sync_progress.nodes_processed}
                          {model.sync_progress.nodes_total > 0 && ` / ${model.sync_progress.nodes_total}`} nodes
                          {model.sync_progress.current_node && ` - ${model.sync_progress.current_node}`}
                        </Typography>
                      )}
                      {model.sync_status !== "syncing" && model.stats && (
                        <Typography variant="caption" color="textSecondary">
                          {model.stats.nodes_count} nodes, {model.stats.diagrams_count} diagrams
                        </Typography>
                      )}
                    </Box>
                  </TableCell>
                </TableRow>
              ))
            )}
          </TableBody>
        </Table>
      </TableContainer>

      <Snackbar
        open={snackbar.open}
        autoHideDuration={6000}
        onClose={handleCloseSnackbar}
        anchorOrigin={{ vertical: "bottom", horizontal: "right" }}
      >
        <Alert
          onClose={handleCloseSnackbar}
          severity={snackbar.severity}
          sx={{ width: "100%" }}
        >
          {snackbar.message}
        </Alert>
      </Snackbar>
    </Box>
  );
}
