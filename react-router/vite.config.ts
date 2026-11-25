import { reactRouter } from '@react-router/dev/vite'
import { defineConfig } from 'vite'
import tsconfigPaths from 'vite-tsconfig-paths'

export default defineConfig({
  server: { port: 3318, strictPort: true },
  plugins: [reactRouter(), tsconfigPaths()],
})
