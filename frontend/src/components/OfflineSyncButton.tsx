import { useState } from 'react'
import { api } from '../api/client'

interface OfflineSyncButtonProps {
  modelId: number
}

export default function OfflineSyncButton({ modelId }: OfflineSyncButtonProps) {
  const [status, setStatus] = useState<'idle' | 'syncing' | 'synced'>('idle')

  const handleSync = async () => {
    setStatus('syncing')
    try {
      await api.syncModel(modelId)
      setStatus('synced')
    } catch (error) {
      console.error('Sync failed:', error)
      setStatus('idle')
    }
  }

  return (
    <button
      onClick={handleSync}
      disabled={status === 'syncing'}
      className={`px-4 py-2 rounded-lg font-medium ${
        status === 'synced'
          ? 'bg-green-600 text-white'
          : status === 'syncing'
          ? 'bg-gray-400 text-white cursor-not-allowed'
          : 'bg-blue-600 text-white hover:bg-blue-700'
      }`}
    >
      {status === 'syncing'
        ? 'Downloading...'
        : status === 'synced'
        ? 'Saved for Offline'
        : 'Download for Offline'}
    </button>
  )
}

