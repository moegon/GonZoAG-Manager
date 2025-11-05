import { useParams } from 'react-router-dom'
import { useState, useEffect } from 'react'
import PartList from '../components/PartList'
import { api, Diagram, Part } from '../api/client'

export default function DiagramView() {
  const { diagramId } = useParams<{ diagramId: string }>()
  const [diagram, setDiagram] = useState<Diagram | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    if (diagramId) {
      loadDiagram()
    }
  }, [diagramId])

  const loadDiagram = async () => {
    setLoading(true)
    try {
      // This would need the actual node ID or diagram ID
      // For now, using a placeholder
      const data = await api.getSidebysidePage({
        diagramId: Number(diagramId),
      })
      setDiagram(data)
    } catch (error) {
      console.error('Failed to load diagram:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return <div className="text-gray-600 dark:text-gray-400">Loading diagram...</div>
  }

  if (!diagram) {
    return <div>Diagram not found</div>
  }

  return (
    <div className="space-y-6">
      <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
        {diagram.name}
      </h1>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div>
          {diagram.image && (
            <img
              src={`data:image/png;base64,${diagram.image}`}
              alt={diagram.name}
              className="w-full rounded-lg shadow"
            />
          )}
        </div>

        <div>
          <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">
            Parts
          </h2>
          {diagram.parts && diagram.parts.length > 0 ? (
            <PartList parts={diagram.parts} />
          ) : (
            <div className="text-gray-600 dark:text-gray-400">No parts found</div>
          )}
        </div>
      </div>
    </div>
  )
}

