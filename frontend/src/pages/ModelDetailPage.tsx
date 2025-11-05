import { useParams, useNavigate } from 'react-router-dom'
import { useState } from 'react'
import NavigationTree from '../components/NavigationTree'
import OfflineSyncButton from '../components/OfflineSyncButton'
import { NavigationNode } from '../api/client'

export default function ModelDetailPage() {
  const { modelId } = useParams<{ modelId: string }>()
  const navigate = useNavigate()
  const [selectedNode, setSelectedNode] = useState<NavigationNode | null>(null)

  if (!modelId) {
    return <div>Model ID required</div>
  }

  const handleNodeClick = (node: NavigationNode) => {
    setSelectedNode(node)
    if (node.diagramId) {
      navigate(`/diagram/${node.diagramId}`)
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-3xl font-bold text-gray-900 dark:text-white">
          Model {modelId}
        </h1>
        <OfflineSyncButton modelId={Number(modelId)} />
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-1">
          <h2 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">
            Navigation
          </h2>
          <div className="bg-white dark:bg-gray-800 p-4 rounded-lg shadow">
            <NavigationTree
              modelId={Number(modelId)}
              onNodeClick={handleNodeClick}
            />
          </div>
        </div>

        <div className="lg:col-span-2">
          {selectedNode && (
            <div className="bg-white dark:bg-gray-800 p-6 rounded-lg shadow">
              <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-4">
                {selectedNode.title}
              </h3>
              <p className="text-gray-600 dark:text-gray-400">
                Select a diagram from the navigation tree to view parts.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}

