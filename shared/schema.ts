import { z } from "zod";

// Базовые типы данных
export interface User {
  id: string;
  name: string;
  email?: string;
  avatar?: string;
  createdAt: Date;
}

export interface Conversation {
  id: string;
  userId: string;
  title: string;
  aiModel: string;
  systemPrompt?: string;
  temperature: number;
  maxTokens: number;
  isActive: boolean;
  createdAt: Date;
  updatedAt: Date;
}

export interface Message {
  id: string;
  conversationId: string;
  role: "user" | "assistant" | "system";
  content: string;
  metadata?: {
    tokensUsed?: number;
    processingTime?: number;
    model?: string;
  };
  createdAt: Date;
}

export interface AiModel {
  id: string;
  name: string;
  provider: "openai" | "deeppavlov" | "custom";
  modelId: string;
  description?: string;
  maxTokens: number;
  supportedLanguages: string[];
  isAvailable: boolean;
  createdAt: Date;
}

export interface PromptPreset {
  id: string;
  name: string;
  description?: string;
  systemPrompt: string;
  category: "assistant" | "creative" | "technical" | "analysis";
  isPublic: boolean;
  userId: string;
  createdAt: Date;
}

// Схемы валидации
export const insertUserSchema = z.object({
  name: z.string().min(1, "Имя обязательно"),
  email: z.string().email().optional(),
  avatar: z.string().optional(),
});

export const insertConversationSchema = z.object({
  userId: z.string(),
  title: z.string().min(1, "Название диалога обязательно"),
  aiModel: z.string().default("deeppavlov-rubert"),
  systemPrompt: z.string().optional(),
  temperature: z.number().min(0).max(100).default(70),
  maxTokens: z.number().min(100).max(4000).default(2000),
  isActive: z.boolean().default(true),
});

export const insertMessageSchema = z.object({
  conversationId: z.string(),
  role: z.enum(["user", "assistant", "system"]),
  content: z.string().min(1, "Сообщение не может быть пустым"),
  metadata: z.object({
    tokensUsed: z.number().optional(),
    processingTime: z.number().optional(),
    model: z.string().optional(),
  }).optional(),
});

export const insertAiModelSchema = z.object({
  name: z.string().min(1, "Название модели обязательно"),
  provider: z.enum(["openai", "deeppavlov", "custom"]),
  modelId: z.string(),
  description: z.string().optional(),
  maxTokens: z.number().default(4000),
  supportedLanguages: z.array(z.string()),
  isAvailable: z.boolean().default(true),
});

export const insertPromptPresetSchema = z.object({
  name: z.string().min(1, "Название пресета обязательно"),
  description: z.string().optional(),
  systemPrompt: z.string().min(1, "Системный промпт обязателен"),
  category: z.enum(["assistant", "creative", "technical", "analysis"]),
  isPublic: z.boolean().default(false),
  userId: z.string(),
});

// Типы для вставки
export type InsertUser = z.infer<typeof insertUserSchema>;
export type InsertConversation = z.infer<typeof insertConversationSchema>;
export type InsertMessage = z.infer<typeof insertMessageSchema>;
export type InsertAiModel = z.infer<typeof insertAiModelSchema>;
export type InsertPromptPreset = z.infer<typeof insertPromptPresetSchema>;

// Дополнительные типы для API
export type ChatRequest = {
  message: string;
  conversationId?: string;
  systemPrompt?: string;
  temperature?: number;
  maxTokens?: number;
  model?: string;
};

export type ChatResponse = {
  response: string;
  conversationId: string;
  messageId: string;
  tokensUsed: number;
  processingTime: number;
};