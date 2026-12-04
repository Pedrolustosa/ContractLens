import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'

import { useSession } from '../hooks/use-session'

import { authKeys, fetchCurrentUser, loginUser, registerUser } from './auth.api'

export function useLogin() {
  const signIn = useSession((state) => state.signIn)
  return useMutation({
    mutationFn: loginUser,
    onSuccess: (session) => {
      signIn({
        token: session.accessToken,
        expiresIn: session.expiresIn,
        user: session.user,
      })
    },
  })
}

export function useRegister() {
  return useMutation({
    mutationFn: registerUser,
  })
}

export function useCurrentUser() {
  const token = useSession((state) => state.token)
  return useQuery({
    queryKey: authKeys.me(),
    queryFn: fetchCurrentUser,
    enabled: Boolean(token),
  })
}

export function useSignOut() {
  const queryClient = useQueryClient()
  const signOut = useSession((state) => state.signOut)
  return () => {
    signOut()
    queryClient.clear()
  }
}
