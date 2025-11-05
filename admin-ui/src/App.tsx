import { BrowserRouter as Router, Routes, Route } from "react-router-dom";
import { ThemeProvider, createTheme, CssBaseline } from "@mui/material";
import Layout from "./layout/Layout";
import MonitoringDashboard from "./pages/MonitoringDashboard";
import TraceExplorer from "./pages/TraceExplorer";
import TraceDetail from "./pages/TraceDetail";
import ModelSyncManagement from "./pages/ModelSyncManagement";
import DataBrowser from "./pages/DataBrowser";
import EndpointTester from "./pages/EndpointTester";

const theme = createTheme({
  palette: {
    mode: "dark",
  },
});

function App() {
  return (
    <ThemeProvider theme={theme}>
      <CssBaseline />
      <Router>
        <Layout>
          <Routes>
            <Route path="/" element={<MonitoringDashboard />} />
            <Route path="/monitoring" element={<MonitoringDashboard />} />
            <Route path="/traces" element={<TraceExplorer />} />
            <Route path="/traces/:traceId" element={<TraceDetail />} />
            <Route path="/model-sync" element={<ModelSyncManagement />} />
            <Route path="/data-browser" element={<DataBrowser />} />
            <Route path="/endpoint-tester" element={<EndpointTester />} />
          </Routes>
        </Layout>
      </Router>
    </ThemeProvider>
  );
}

export default App;
