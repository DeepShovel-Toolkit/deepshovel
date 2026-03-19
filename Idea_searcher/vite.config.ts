import path from 'path';
import { defineConfig, loadEnv } from 'vite';
import react from '@vitejs/plugin-react';

export default defineConfig(({ mode }) => {
    const env = loadEnv(mode, '.', '');
    
    // 支持子路径部署：可以通过环境变量配置 base 路径
    // 如果部署到 https://aceranking.acemap.cn/#/idea_searcher_youqi
    // 则设置 VITE_BASE_PATH=/idea_searcher_youqi
    const basePath = env.VITE_BASE_PATH || '/';
    
    return {
      base: basePath,  // 配置基础路径，用于子路径部署
      server: {
        port: 3000,
        host: '0.0.0.0',  // 监听所有网络接口，允许公网访问
      },
      plugins: [react()],
      define: {
        'process.env.API_KEY': JSON.stringify(env.GEMINI_API_KEY),
        'process.env.GEMINI_API_KEY': JSON.stringify(env.GEMINI_API_KEY),
      },
      resolve: {
        alias: {
          '@': path.resolve(__dirname, '.'),
        }
      },
      build: {
        // 确保构建时也使用正确的 base 路径
        outDir: 'dist',
        assetsDir: 'assets',
      },
      // Vite 会自动处理以 VITE_ 开头的环境变量，无需手动 define
      // 只需在 .env 文件中设置 VITE_API_BASE_URL 和 VITE_BASE_PATH 即可
    };
});
