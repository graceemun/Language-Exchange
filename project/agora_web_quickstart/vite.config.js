import { defineConfig } from 'vite';
import { readFileSync } from 'fs';

export default defineConfig({
  server: {
    host: '0.0.0.0',
    port: 5000,
    https: {
      key: readFileSync('./server.key'),
      cert: readFileSync('./server.cert')
    }
  }
});

