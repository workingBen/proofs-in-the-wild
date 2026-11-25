import { useFetcher } from 'react-router'
import { Sun, Moon, Monitor } from 'lucide-react'
import type { ThemeExtended } from '~/utils/theme'

const THEME_PATH = '/resources/update-theme'

export function ThemeSwitcherHome() {
  const fetcher = useFetcher({ key: 'theme-fetcher' })
  const themes: ThemeExtended[] = ['light', 'dark', 'system']

  return (
    <fetcher.Form method="POST" action={THEME_PATH} className="flex">
      {themes.map((theme) => (
        <button
          key={theme}
          type="submit"
          name="theme"
          value={theme}
          aria-label={`${theme} theme`}
          className="flex h-10 w-10 items-center justify-center">
          {theme === 'light' ? (
            <Sun className="h-4 w-4 text-primary/80 hover:text-primary" />
          ) : theme === 'dark' ? (
            <Moon className="h-4 w-4 text-primary/80 hover:text-primary" />
          ) : (
            <Monitor className="h-4 w-4 text-primary/80 hover:text-primary" />
          )}
        </button>
      ))}
    </fetcher.Form>
  )
}
