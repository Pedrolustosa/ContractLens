import { useState, type DragEvent } from 'react'

/** Estado e handlers de arrastar-e-soltar de um único arquivo. */
export function useFileDrop(onFile: (file: File) => void, disabled = false) {
  const [isDragging, setIsDragging] = useState(false)

  const dropProps = {
    onDragOver: (event: DragEvent) => {
      event.preventDefault()
      if (!disabled) setIsDragging(true)
    },
    onDragLeave: () => setIsDragging(false),
    onDrop: (event: DragEvent) => {
      event.preventDefault()
      setIsDragging(false)
      const file = event.dataTransfer.files[0]
      if (file && !disabled) onFile(file)
    },
  }

  return { isDragging, dropProps }
}
