import { type RouteConfig, index, route } from '@react-router/dev/routes'

export default [
  index('routes/home.tsx'),
  route('resources/update-theme', 'routes/update-theme.ts'),
] satisfies RouteConfig
