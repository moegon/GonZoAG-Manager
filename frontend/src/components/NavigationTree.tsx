import { useState, useEffect } from 'react'
import { NavigationNode, api } from '../api/client'

interface NavigationTreeProps {
  modelId: number
  parentId?: number
  onNodeClick?: (node: NavigationNode) => void
}

export default function NavigationTree({ modelId, parentId, onNodeClick }: NavigationTreeProps) {
  const [nodes, setNodes] = useState<NavigationNode[]>([])
  const [loading, setLoading] = useState(true)
  const [expanded, setExpanded] = useState<Set<number>>(new Set())

  useEffect(() => {
    loadNodes()
  }, [modelId, parentId])

  const loadNodes = async () => {
    setLoading(true)
    try {
      const data = await api.getNavigationChildren({
        modelId,
        parentId: parentId || null,
      })
      setNodes(data)
    } catch (error) {
      console.error('Failed to load nodes:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleToggle = (nodeId: number) => {
    const newExpanded = new Set(expanded)
    if (newExpanded.has(nodeId)) {
      newExpanded.delete(nodeId)
    } else {
      newExpanded.add(nodeId)
    }
    setExpanded(newExpanded)
  }

  if (loading) {
    return <div className="text-gray-600 dark:text-gray-400">Loading...</div>
  }

  return (
    <ul className="space-y-1">
      {nodes.map((node) => (
        <li key={node.id}>
          <div className="flex items-center gap-2">
            {node.children && node.children.length > 0 && (
              <button
                onClick={() => handleToggle(node.id)}
                className="text-gray-600 dark:text-gray-400 hover:text-gray-900 dark:hover:text-white"
              >
                {expanded.has(node.id) ? '−' : '+'}
              </button>
            )}
            <button
              onClick={() => onNodeClick?.(node)}
              className="text-left hover:text-blue-600 dark:hover:text-blue-400"
            >
              {node.title}
            </button>
          </div>
          {expanded.has(node.id) && node.children && (
            <div className="ml-6 mt-1">
              <NavigationTree
                modelId={modelId}
                parentId={node.id}
                onNodeClick={onNodeClick}
              />
            </div>
          )}
        </li>
      ))}
    </ul>
  )
}

