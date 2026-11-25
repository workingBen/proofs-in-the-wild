import { data } from 'react-router'
import type { Route } from './+types/update-theme'
import { isTheme, setTheme } from '~/utils/theme'

export const ROUTE_PATH = '/resources/update-theme' as const

export async function action({ request }: Route.ActionArgs) {
  const theme = (await request.formData()).get('theme')
  if (!isTheme(theme)) {
    throw data('Invalid theme', { status: 400 })
  }
  return data(null, { headers: { 'Set-Cookie': setTheme(theme) } })
}
