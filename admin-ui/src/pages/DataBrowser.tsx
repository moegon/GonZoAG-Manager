import { useState, useEffect } from "react";
import {
  Box,
  Typography,
  Tabs,
  Tab,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Paper,
  CircularProgress,
  Pagination,
  Snackbar,
  Alert,
  Chip,
} from "@mui/material";
import { backendApi } from "../api/backendClient";

interface TabPanelProps {
  children?: React.ReactNode;
  index: number;
  value: number;
}

function TabPanel(props: TabPanelProps) {
  const { children, value, index, ...other } = props;
  return (
    <div
      role="tabpanel"
      hidden={value !== index}
      id={`tabpanel-${index}`}
      aria-labelledby={`tab-${index}`}
      {...other}
    >
      {value === index && <Box sx={{ p: 3 }}>{children}</Box>}
    </div>
  );
}

interface PaginatedResponse<T> {
  items: T[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

interface Model {
  id: number;
  model_name: string;
  last_synced: string | null;
  sync_status: string;
}

interface Node {
  id: number;
  node_id: string;
  node_name: string;
  model_id: number;
  parent_id: number | null;
}

interface Diagram {
  id: number;
  diagram_id: string;
  diagram_name: string;
  node_id: number;
  model_id: number;
}

interface Part {
  id: number;
  part_number: string;
  part_name: string;
  diagram_id: number;
}

export default function DataBrowser() {
  const [value, setValue] = useState(0);
  const [loading, setLoading] = useState(false);
  const [page, setPage] = useState(1);
  const [pageSize] = useState(20);
  const [snackbar, setSnackbar] = useState<{
    open: boolean;
    message: string;
    severity: "success" | "error" | "info";
  }>({ open: false, message: "", severity: "info" });

  // Data states
  const [models, setModels] = useState<PaginatedResponse<Model> | null>(null);
  const [nodes, setNodes] = useState<PaginatedResponse<Node> | null>(null);
  const [diagrams, setDiagrams] = useState<PaginatedResponse<Diagram> | null>(null);
  const [parts, setParts] = useState<PaginatedResponse<Part> | null>(null);

  const handleChange = (_event: React.SyntheticEvent, newValue: number) => {
    setValue(newValue);
    setPage(1); // Reset to first page when switching tabs
  };

  useEffect(() => {
    loadData();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [value, page]);

  const loadData = async () => {
    setLoading(true);
    try {
      switch (value) {
        case 0: // Models
          const modelsData = await backendApi.getModels(page, pageSize);
          setModels(modelsData);
          break;
        case 1: // Nodes
          const nodesData = await backendApi.getNodes(page, pageSize);
          setNodes(nodesData);
          break;
        case 2: // Diagrams
          const diagramsData = await backendApi.getDiagrams(page, pageSize);
          setDiagrams(diagramsData);
          break;
        case 3: // Parts
          const partsData = await backendApi.getParts(page, pageSize);
          setParts(partsData);
          break;
      }
    } catch (error: unknown) {
      console.error("Failed to load data:", error);
      const errorMessage =
        error instanceof Error ? error.message : "Failed to load data";
      setSnackbar({
        open: true,
        message: errorMessage,
        severity: "error",
      });
    } finally {
      setLoading(false);
    }
  };

  const formatDate = (dateString: string | null) => {
    if (!dateString) return "Never";
    try {
      return new Date(dateString).toLocaleString();
    } catch {
      return dateString;
    }
  };

  const getSyncStatusColor = (status: string) => {
    switch (status) {
      case "synced":
        return "success";
      case "syncing":
        return "warning";
      case "failed":
        return "error";
      default:
        return "default";
    }
  };

  return (
    <Box>
      <Typography variant="h4" gutterBottom>
        Data Browser
      </Typography>
      <Typography variant="body2" color="textSecondary" gutterBottom>
        Browse cached data in the SQLite database
      </Typography>

      <Box sx={{ borderBottom: 1, borderColor: "divider", mt: 3 }}>
        <Tabs value={value} onChange={handleChange}>
          <Tab label="Models" />
          <Tab label="Nodes" />
          <Tab label="Diagrams" />
          <Tab label="Parts" />
        </Tabs>
      </Box>

      <TabPanel value={value} index={0}>
        {loading ? (
          <Box sx={{ display: "flex", justifyContent: "center", p: 3 }}>
            <CircularProgress />
          </Box>
        ) : (
          <>
            <TableContainer component={Paper}>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>ID</TableCell>
                    <TableCell>Model Name</TableCell>
                    <TableCell>Sync Status</TableCell>
                    <TableCell>Last Synced</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {models && models.items.length > 0 ? (
                    models.items.map((model) => (
                      <TableRow key={model.id}>
                        <TableCell>{model.id}</TableCell>
                        <TableCell>{model.model_name}</TableCell>
                        <TableCell>
                          <Chip
                            label={model.sync_status || "not_synced"}
                            color={getSyncStatusColor(
                              model.sync_status || "not_synced"
                            )}
                            size="small"
                          />
                        </TableCell>
                        <TableCell>{formatDate(model.last_synced)}</TableCell>
                      </TableRow>
                    ))
                  ) : (
                    <TableRow>
                      <TableCell colSpan={4} align="center">
                        No models found
                      </TableCell>
                    </TableRow>
                  )}
                </TableBody>
              </Table>
            </TableContainer>
            {models && models.total_pages > 1 && (
              <Box sx={{ display: "flex", justifyContent: "center", mt: 2 }}>
                <Pagination
                  count={models.total_pages}
                  page={page}
                  onChange={(_e, newPage) => setPage(newPage)}
                  color="primary"
                />
              </Box>
            )}
            {models && (
              <Typography variant="body2" color="textSecondary" sx={{ mt: 1 }}>
                Showing {models.items.length} of {models.total} models
              </Typography>
            )}
          </>
        )}
      </TabPanel>

      <TabPanel value={value} index={1}>
        {loading ? (
          <Box sx={{ display: "flex", justifyContent: "center", p: 3 }}>
            <CircularProgress />
          </Box>
        ) : (
          <>
            <TableContainer component={Paper}>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>ID</TableCell>
                    <TableCell>Node ID</TableCell>
                    <TableCell>Node Name</TableCell>
                    <TableCell>Model ID</TableCell>
                    <TableCell>Parent ID</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {nodes && nodes.items.length > 0 ? (
                    nodes.items.map((node) => (
                      <TableRow key={node.id}>
                        <TableCell>{node.id}</TableCell>
                        <TableCell>{node.node_id}</TableCell>
                        <TableCell>{node.node_name}</TableCell>
                        <TableCell>{node.model_id}</TableCell>
                        <TableCell>{node.parent_id || "N/A"}</TableCell>
                      </TableRow>
                    ))
                  ) : (
                    <TableRow>
                      <TableCell colSpan={5} align="center">
                        No nodes found
                      </TableCell>
                    </TableRow>
                  )}
                </TableBody>
              </Table>
            </TableContainer>
            {nodes && nodes.total_pages > 1 && (
              <Box sx={{ display: "flex", justifyContent: "center", mt: 2 }}>
                <Pagination
                  count={nodes.total_pages}
                  page={page}
                  onChange={(_e, newPage) => setPage(newPage)}
                  color="primary"
                />
              </Box>
            )}
            {nodes && (
              <Typography variant="body2" color="textSecondary" sx={{ mt: 1 }}>
                Showing {nodes.items.length} of {nodes.total} nodes
              </Typography>
            )}
          </>
        )}
      </TabPanel>

      <TabPanel value={value} index={2}>
        {loading ? (
          <Box sx={{ display: "flex", justifyContent: "center", p: 3 }}>
            <CircularProgress />
          </Box>
        ) : (
          <>
            <TableContainer component={Paper}>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>ID</TableCell>
                    <TableCell>Diagram ID</TableCell>
                    <TableCell>Diagram Name</TableCell>
                    <TableCell>Node ID</TableCell>
                    <TableCell>Model ID</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {diagrams && diagrams.items.length > 0 ? (
                    diagrams.items.map((diagram) => (
                      <TableRow key={diagram.id}>
                        <TableCell>{diagram.id}</TableCell>
                        <TableCell>{diagram.diagram_id}</TableCell>
                        <TableCell>{diagram.diagram_name}</TableCell>
                        <TableCell>{diagram.node_id}</TableCell>
                        <TableCell>{diagram.model_id}</TableCell>
                      </TableRow>
                    ))
                  ) : (
                    <TableRow>
                      <TableCell colSpan={5} align="center">
                        No diagrams found
                      </TableCell>
                    </TableRow>
                  )}
                </TableBody>
              </Table>
            </TableContainer>
            {diagrams && diagrams.total_pages > 1 && (
              <Box sx={{ display: "flex", justifyContent: "center", mt: 2 }}>
                <Pagination
                  count={diagrams.total_pages}
                  page={page}
                  onChange={(_e, newPage) => setPage(newPage)}
                  color="primary"
                />
              </Box>
            )}
            {diagrams && (
              <Typography variant="body2" color="textSecondary" sx={{ mt: 1 }}>
                Showing {diagrams.items.length} of {diagrams.total} diagrams
              </Typography>
            )}
          </>
        )}
      </TabPanel>

      <TabPanel value={value} index={3}>
        {loading ? (
          <Box sx={{ display: "flex", justifyContent: "center", p: 3 }}>
            <CircularProgress />
          </Box>
        ) : (
          <>
            <TableContainer component={Paper}>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>ID</TableCell>
                    <TableCell>Part Number</TableCell>
                    <TableCell>Part Name</TableCell>
                    <TableCell>Diagram ID</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {parts && parts.items.length > 0 ? (
                    parts.items.map((part) => (
                      <TableRow key={part.id}>
                        <TableCell>{part.id}</TableCell>
                        <TableCell>{part.part_number}</TableCell>
                        <TableCell>{part.part_name}</TableCell>
                        <TableCell>{part.diagram_id}</TableCell>
                      </TableRow>
                    ))
                  ) : (
                    <TableRow>
                      <TableCell colSpan={4} align="center">
                        No parts found
                      </TableCell>
                    </TableRow>
                  )}
                </TableBody>
              </Table>
            </TableContainer>
            {parts && parts.total_pages > 1 && (
              <Box sx={{ display: "flex", justifyContent: "center", mt: 2 }}>
                <Pagination
                  count={parts.total_pages}
                  page={page}
                  onChange={(_e, newPage) => setPage(newPage)}
                  color="primary"
                />
              </Box>
            )}
            {parts && (
              <Typography variant="body2" color="textSecondary" sx={{ mt: 1 }}>
                Showing {parts.items.length} of {parts.total} parts
              </Typography>
            )}
          </>
        )}
      </TabPanel>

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
