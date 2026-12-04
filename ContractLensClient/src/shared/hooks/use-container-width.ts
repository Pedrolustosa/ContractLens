import { useCallback, useState } from 'react'

/** Ignore sub-pixel / scrollbar flicker so consumers (e.g. react-pdf) do not reload in a loop. */
const WIDTH_EPSILON_PX = 2

export function useContainerWidth(): [number, (node: HTMLElement | null) => void | (() => void)] {
  const [width, setWidth] = useState(0)
  const ref = useCallback((node: HTMLElement | null) => {
    if (!node) return undefined

    const commit = (next: number) => {
      const rounded = Math.round(next)
      setWidth((prev) => (Math.abs(prev - rounded) <= WIDTH_EPSILON_PX ? prev : rounded))
    }

    commit(node.clientWidth)
    if (typeof ResizeObserver === 'undefined') return undefined

    const observer = new ResizeObserver(([entry]) => {
      if (entry) commit(entry.contentRect.width)
    })
    observer.observe(node)
    return () => observer.disconnect()
  }, [])
  return [width, ref]
}
