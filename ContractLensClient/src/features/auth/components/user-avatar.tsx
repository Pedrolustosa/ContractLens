import { cn } from '@/shared/lib/cn'

import { initials } from '../lib/initials'

interface UserAvatarProps {
  name: string
  className?: string
}

export function UserAvatar({ name, className }: UserAvatarProps) {
  return (
    <span
      aria-hidden
      className={cn(
        'inline-flex size-9 items-center justify-center rounded-full bg-brand text-sm font-semibold text-brand-fg',
        className,
      )}
    >
      {initials(name)}
    </span>
  )
}
