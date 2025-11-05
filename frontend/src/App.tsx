import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import SearchPage from './pages/SearchPage'
import ModelDetailPage from './pages/ModelDetailPage'
import DiagramView from './pages/DiagramView'
import { useEffect } from 'react'

function App() {
  useEffect(() => {
    // Register service worker for PWA
    if ('serviceWorker' in navigator) {
      navigator.serviceWorker.register('/sw.js').catch(() => {
        // Service worker registration failed, but app should still work
      })
    }
  }, [])

  return (
    <Router>
      <Layout>
        <Routes>
          <Route path="/" element={<SearchPage />} />
          <Route path="/model/:modelId" element={<ModelDetailPage />} />
          <Route path="/diagram/:diagramId" element={<DiagramView />} />
        </Routes>
      </Layout>
    </Router>
  )
}

export default App

