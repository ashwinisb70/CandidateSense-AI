import { useEffect, useRef, useState } from 'react'
import { RotateCw } from 'lucide-react'
import { checkBackendHealth } from '../../services/healthService'

type ConnectionStatus = 'checking' | 'connected' | 'disconnected'

export function BackendStatus() {
  const [status, setStatus] = useState<ConnectionStatus>('checking')
  const [errorMessage, setErrorMessage] = useState('')
  const [retryVersion, setRetryVersion] = useState(0)
  const controllerRef = useRef<AbortController | null>(null)

  useEffect(() => {
    const controller = new AbortController()
    controllerRef.current = controller
    let active = true

    void checkBackendHealth({ signal: controller.signal }).then((result) => {
      if (!active || controller.signal.aborted) {
        return
      }
      setStatus(result.connected ? 'connected' : 'disconnected')
      setErrorMessage(result.connected ? '' : result.message)
    })

    return () => {
      active = false
      controller.abort()
    }
  }, [retryVersion])

  const indicatorClass =
    status === 'connected'
      ? 'bg-emerald-500'
      : status === 'disconnected'
        ? 'bg-red-500'
        : 'bg-amber-400'

  const label =
    status === 'connected'
      ? 'Backend Connected'
      : status === 'disconnected'
        ? 'Backend Disconnected'
        : 'Checking connection'

  return (
    <div className="relative flex items-center gap-2">
      <span
        className={`h-2.5 w-2.5 rounded-full ${indicatorClass} ${
          status === 'checking' ? 'animate-pulse' : ''
        }`}
        aria-hidden="true"
      />
      <span className="hidden text-xs font-medium text-slate-600 md:inline">
        {label}
      </span>
      {status === 'disconnected' && (
        <button
          type="button"
          onClick={() => {
            setStatus('checking')
            setErrorMessage('')
            setRetryVersion((current) => current + 1)
          }}
          className="rounded p-1 text-slate-500 hover:bg-slate-100 hover:text-slate-700"
          title={errorMessage || 'Retry backend connection'}
          aria-label="Retry backend connection"
        >
          <RotateCw className="h-4 w-4" />
        </button>
      )}
      {status === 'disconnected' && errorMessage && (
        <div className="absolute right-0 top-full mt-2 w-72 rounded-lg border border-red-100 bg-white p-3 text-xs leading-5 text-slate-600 shadow-lg">
          {errorMessage}
        </div>
      )}
    </div>
  )
}
