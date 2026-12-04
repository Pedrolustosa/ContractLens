import { useCallback, useState } from 'react'

/** Mede a largura de um elemento via ResizeObserver (sem useEffect: usa ref callback). */
export function useContainerWidth(): [number, (node: HTMLElement | null) => void | (() => void)] {
  const [width, setWidth] = useState(0)
  const ref = useCallback((node: HTMLElement | null) => {
    if (!node) return undefined
    setWidth(node.clientWidth)
    if (typeof ResizeObserver === 'undefined') return undefined
    const observer = new ResizeObserver(([entry]) => {
      if (entry) setWidth(entry.contentRect.width)
    })
    observer.observe(node)
    return () => observer.disconnect()
  }, [])
  return [width, ref]
}
