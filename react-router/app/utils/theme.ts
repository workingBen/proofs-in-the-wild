import { parse, serialize } from 'cookie'
import { useFetcher, useRouteLoaderData } from 'react-router'

export const THEME_COOKIE_KEY = '_theme'
export type Theme = 'light' | 'dark'
export type ThemeExtended = Theme | 'system'

const THEMES: ThemeExtended[] = ['light', 'dark', 'system']

export function isTheme(value: unknown): value is ThemeExtended {
  return typeof value === 'string' && (THEMES as string[]).includes(value)
}

/**
 * Returns the theme saved in the cookie, or null if there is none.
 */
export function getTheme(request: Request): Theme | null {
  const cookieHeader = request.headers.get('Cookie')
  const parsed = cookieHeader ? parse(cookieHeader)[THEME_COOKIE_KEY] : undefined
  return parsed === 'light' || parsed === 'dark' ? parsed : null
}

/**
 * Returns a serialized cookie for the given theme. "system" clears the cookie.
 */
export function setTheme(theme: ThemeExtended) {
  if (theme === 'system') {
    return serialize(THEME_COOKIE_KEY, '', { path: '/', maxAge: -1, sameSite: 'lax' })
  }
  return serialize(THEME_COOKIE_KEY, theme, { path: '/', maxAge: 31536000, sameSite: 'lax' })
}

/**
 * While the theme is being changed, returns the value it is being changed to.
 */
export function useOptimisticThemeMode(): ThemeExtended | undefined {
  const themeFetcher = useFetcher({ key: 'theme-fetcher' })
  const theme = themeFetcher.formData?.get('theme')
  return isTheme(theme) ? theme : undefined
}

/**
 * Returns the theme to render: the pending choice, then the saved cookie, then light.
 */
export function useTheme(): Theme {
  const data = useRouteLoaderData<{ theme: Theme | null }>('root')
  const optimistic = useOptimisticThemeMode()
  if (optimistic) return optimistic === 'system' ? 'light' : optimistic
  return data?.theme ?? 'light'
}
