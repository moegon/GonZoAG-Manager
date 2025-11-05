import { useState, useEffect } from 'react'
import { useSearchParams } from 'react-router-dom'
import SearchInput from '../components/SearchInput'
import { api, Model } from '../api/client'

export default function SearchPage() {
  const [searchParams] = useSearchParams()
  const [models, setModels] = useState<Model[]>([])
  const [loading, setLoading] = useState(false)
  const query = searchParams.get('q') || ''

  useEffect(() => {
    if (query) {
      searchModels(query)
    }
  }, [query])

  const searchModels = async (q: string) => {
    setLoading(true)
    try {
      const results = await api.searchModel(q)
      setModels(results)
    } catch (error) {
      console.error('Search failed:', error)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="space-y-8">
      <div className="text-center">
        <h1 className="text-4xl font-bold text-gray-900 dark:text-white mb-4">
          John Deere Parts Catalog
        </h1>
        <p className="text-gray-600 dark:text-gray-400 mb-8">
          Search for equipment models
        </p>
        <SearchInput />
      </div>

      {loading && (
        <div className="text-center text-gray-600 dark:text-gray-400">
          Searching...
        </div>
      )}

      {!loading && models.length > 0 && (
        <div className="space-y-4">
          <h2 className="text-2xl font-semibold text-gray-900 dark:text-white">
            Results
          </h2>
          <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-3">
            {models.map((model) => (
              <a
                key={model.id}
                href={`/model/${model.id}`}
                className="block p-6 bg-white dark:bg-gray-800 rounded-lg shadow hover:shadow-lg transition-shadow"
              >
                <h3 className="text-xl font-semibold text-gray-900 dark:text-white">
                  {model.name}
                </h3>
              </a>
            ))}
          </div>
        </div>
      )}

      {!loading && query && models.length === 0 && (
        <div className="text-center text-gray-600 dark:text-gray-400">
          No results found for "{query}"
        </div>
      )}
    </div>
  )
}

