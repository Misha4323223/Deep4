import { Router } from "express";
import { storage } from "./storage";
import { 
  insertConversationSchema, 
  insertMessageSchema, 
  ChatRequest, 
  ChatResponse 
} from "../shared/schema";
import { DeepPavlovService } from "./services/deeppavlov";
import { z } from "zod";

const router = Router();
const deepPavlovService = new DeepPavlovService();

// Получить все диалоги пользователя
router.get("/api/conversations", async (req, res) => {
  try {
    const userId = "default-user"; // В реальном приложении получаем из токена
    const conversations = await storage.getConversationsByUser(userId);
    res.json(conversations);
  } catch (error) {
    res.status(500).json({ error: "Ошибка получения диалогов" });
  }
});

// Создать новый диалог
router.post("/api/conversations", async (req, res) => {
  try {
    const userId = "default-user";
    const data = insertConversationSchema.parse({
      ...req.body,
      userId,
    });
    
    const conversation = await storage.createConversation(data);
    res.json(conversation);
  } catch (error) {
    if (error instanceof z.ZodError) {
      res.status(400).json({ error: "Неверные данные", details: error.errors });
    } else {
      res.status(500).json({ error: "Ошибка создания диалога" });
    }
  }
});

// Получить диалог с сообщениями
router.get("/api/conversations/:id", async (req, res) => {
  try {
    const conversation = await storage.getConversation(req.params.id);
    if (!conversation) {
      return res.status(404).json({ error: "Диалог не найден" });
    }
    
    const messages = await storage.getMessagesByConversation(req.params.id);
    res.json({ conversation, messages });
  } catch (error) {
    res.status(500).json({ error: "Ошибка получения диалога" });
  }
});

// Удалить диалог
router.delete("/api/conversations/:id", async (req, res) => {
  try {
    await storage.deleteConversation(req.params.id);
    res.json({ success: true });
  } catch (error) {
    res.status(500).json({ error: "Ошибка удаления диалога" });
  }
});

// Основной эндпоинт для чата
router.post("/api/chat", async (req, res) => {
  try {
    const startTime = Date.now();
    const chatRequest: ChatRequest = req.body;
    
    // Валидация запроса
    if (!chatRequest.message?.trim()) {
      return res.status(400).json({ error: "Сообщение не может быть пустым" });
    }

    let conversationId = chatRequest.conversationId;
    
    // Создаем новый диалог, если не указан
    if (!conversationId) {
      const conversation = await storage.createConversation({
        userId: "default-user",
        title: chatRequest.message.slice(0, 50) + "...",
        aiModel: chatRequest.model || "deeppavlov-rubert",
        systemPrompt: chatRequest.systemPrompt,
        temperature: chatRequest.temperature || 70,
        maxTokens: chatRequest.maxTokens || 2000,
        isActive: true,
      });
      conversationId = conversation.id;
    }

    // Сохраняем пользовательское сообщение
    const userMessage = await storage.createMessage({
      conversationId,
      role: "user",
      content: chatRequest.message,
    });

    // Получаем историю диалога для контекста
    const messageHistory = await storage.getMessagesByConversation(conversationId, 10);
    
    // Генерируем ответ с помощью DeepPavlov
    const aiResponse = await deepPavlovService.generateResponse({
      message: chatRequest.message,
      history: messageHistory,
      systemPrompt: chatRequest.systemPrompt,
      temperature: chatRequest.temperature || 70,
      maxTokens: chatRequest.maxTokens || 2000,
    });

    // Сохраняем ответ AI
    const assistantMessage = await storage.createMessage({
      conversationId,
      role: "assistant",
      content: aiResponse.content,
      metadata: {
        tokensUsed: aiResponse.tokensUsed,
        processingTime: Date.now() - startTime,
        model: aiResponse.model,
      },
    });

    const response: ChatResponse = {
      response: aiResponse.content,
      conversationId,
      messageId: assistantMessage.id,
      tokensUsed: aiResponse.tokensUsed,
      processingTime: Date.now() - startTime,
    };

    res.json(response);
  } catch (error) {
    console.error("Ошибка в чате:", error);
    res.status(500).json({ 
      error: "Ошибка генерации ответа", 
      details: error instanceof Error ? error.message : "Неизвестная ошибка" 
    });
  }
});

// Получить доступные AI модели
router.get("/api/models", async (req, res) => {
  try {
    const models = await storage.getAvailableAiModels();
    res.json(models);
  } catch (error) {
    res.status(500).json({ error: "Ошибка получения моделей" });
  }
});

// Получить пресеты промптов
router.get("/api/prompt-presets", async (req, res) => {
  try {
    const presets = await storage.getPublicPromptPresets();
    res.json(presets);
  } catch (error) {
    res.status(500).json({ error: "Ошибка получения пресетов" });
  }
});

export default router;