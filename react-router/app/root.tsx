import {
  Links,
  Meta,
  Outlet,
  Scripts,
  ScrollRestoration,
  isRouteErrorResponse,
} from 'react-router'
import type { Route } from './+types/root'
import { getTheme, useTheme } from '~/utils/theme'
import { siteConfig } from '~/utils/brand'

import RootCSS from './root.css?url'

export const meta: Route.MetaFunction = () => {
  return [
    { title: siteConfig.siteTitle },
    { name: 'description', content: siteConfig.siteDescription },
  ]
}

export const links: Route.LinksFunction = () => {
  return [
    { rel: 'stylesheet', href: RootCSS },
    { rel: 'icon', href: '/favicon.ico' },
  ]
}

export async function loader({ request }: Route.LoaderArgs) {
  return { theme: getTheme(request) }
}

export function Layout({ children }: { children: React.ReactNode }) {
  const theme = useTheme()

  return (
    <html lang="en" className={`${theme} overflow-x-hidden`} style={{ colorScheme: theme }}>
      <head>
        <meta charSet="utf-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1" />
        <Meta />
        <Links />
      </head>
      <body className="h-auto w-full">
        {children}
        <ScrollRestoration />
        <Scripts />
      </body>
    </html>
  )
}

export default function App() {
  return <Outlet />
}

export function ErrorBoundary({ error }: Route.ErrorBoundaryProps) {
  let message = 'Oops!'
  let details = 'An unexpected error occurred.'
  if (isRouteErrorResponse(error)) {
    message = error.status === 404 ? '404' : 'Error'
    details = error.status === 404 ? 'The requested page could not be found.' : error.statusText || details
  }
  return (
    <main className="mx-auto flex min-h-screen max-w-screen-md flex-col items-center justify-center gap-2 p-6">
      <h1 className="text-4xl font-bold text-primary">{message}</h1>
      <p className="text-primary/60">{details}</p>
    </main>
  )
}
