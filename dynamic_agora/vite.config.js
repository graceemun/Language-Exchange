import { defineConfig } from 'vite';
import { readFileSync } from 'fs';

export default defineConfig({
  server: {
    host: '0.0.0.0',
    port: 5000,
    https: {
      key: readFileSync('./server.key'),
      cert: readFileSync('./server.cert')
    },
    proxy:{
      '/fetch_rtc_token':{
        target: 'https://4.155.206.53:5173/fetch_rtc_token',
	changeOrigin: true,
	secure: false,
	rewrite: (path) => path.replace(/^\/fetch_rtc_token/, '')
      }
    }
  }
});

