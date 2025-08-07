import express from "express";
import cors from "cors";
import path from "path";
import routes from "./routes";

async function startServer() {
  const app = express();
  const port = parseInt(process.env.PORT || "3001", 10);

  // Middleware
  app.use(cors());
  app.use(express.json({ limit: '10mb' }));
  app.use(express.urlencoded({ extended: true }));

  // API routes
  app.use(routes);

  app.listen(port, '0.0.0.0', () => {
    console.log(`🚀 AI Chat API Server запущен на порту ${port}`);
    console.log(`🔗 API: http://localhost:${port}/api`);
  });
}

// Запускаем сервер
startServer().catch(error => {
  console.error('Ошибка запуска сервера:', error);
  process.exit(1);
});