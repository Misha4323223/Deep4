import { 
  User, InsertUser, 
  Conversation, InsertConversation,
  Message, InsertMessage,
  AiModel, InsertAiModel,
  PromptPreset, InsertPromptPreset,
  ChatRequest, ChatResponse
} from "../shared/schema";

export interface IStorage {
  // Пользователи
  getUser(id: string): Promise<User | null>;
  createUser(user: InsertUser): Promise<User>;
  updateUser(id: string, user: Partial<InsertUser>): Promise<User>;

  // Диалоги
  getConversation(id: string): Promise<Conversation | null>;
  getConversationsByUser(userId: string): Promise<Conversation[]>;
  createConversation(conversation: InsertConversation): Promise<Conversation>;
  updateConversation(id: string, conversation: Partial<InsertConversation>): Promise<Conversation>;
  deleteConversation(id: string): Promise<void>;

  // Сообщения
  getMessage(id: string): Promise<Message | null>;
  getMessagesByConversation(conversationId: string, limit?: number): Promise<Message[]>;
  createMessage(message: InsertMessage): Promise<Message>;
  deleteMessage(id: string): Promise<void>;

  // AI модели
  getAiModel(id: string): Promise<AiModel | null>;
  getAllAiModels(): Promise<AiModel[]>;
  getAvailableAiModels(): Promise<AiModel[]>;
  createAiModel(model: InsertAiModel): Promise<AiModel>;
  updateAiModel(id: string, model: Partial<InsertAiModel>): Promise<AiModel>;

  // Пресеты промптов
  getPromptPreset(id: string): Promise<PromptPreset | null>;
  getPromptPresetsByUser(userId: string): Promise<PromptPreset[]>;
  getPublicPromptPresets(): Promise<PromptPreset[]>;
  createPromptPreset(preset: InsertPromptPreset): Promise<PromptPreset>;
  updatePromptPreset(id: string, preset: Partial<InsertPromptPreset>): Promise<PromptPreset>;
  deletePromptPreset(id: string): Promise<void>;
}

export class MemStorage implements IStorage {
  private users: Map<string, User> = new Map();
  private conversations: Map<string, Conversation> = new Map();
  private messages: Map<string, Message> = new Map();
  private aiModels: Map<string, AiModel> = new Map();
  private promptPresets: Map<string, PromptPreset> = new Map();

  constructor() {
    this.initializeDefaultData();
  }

  private initializeDefaultData() {
    // Создаем пользователя по умолчанию
    const defaultUser: User = {
      id: "default-user",
      name: "Пользователь",
      email: "user@example.com",
      avatar: null,
      createdAt: new Date(),
    };
    this.users.set(defaultUser.id, defaultUser);

    // Создаем доступные AI модели
    const models: AiModel[] = [
      {
        id: "gpt-4o",
        name: "GPT-4 Omni",
        provider: "openai",
        modelId: "gpt-4o",
        description: "Самая продвинутая модель OpenAI для общения",
        maxTokens: 4000,
        supportedLanguages: ["ru", "en", "fr", "de", "es", "it"],
        isAvailable: true,
        createdAt: new Date(),
      },
      {
        id: "gpt-3.5-turbo",
        name: "GPT-3.5 Turbo",
        provider: "openai",
        modelId: "gpt-3.5-turbo",
        description: "Быстрая и эффективная модель для повседневного общения",
        maxTokens: 4000,
        supportedLanguages: ["ru", "en", "fr", "de", "es", "it"],
        isAvailable: true,
        createdAt: new Date(),
      },
      {
        id: "rubert-conversational",
        name: "RuBERT Диалоговый",
        provider: "deeppavlov",
        modelId: "rubert-base-cased",
        description: "Русскоязычная модель на основе DeepPavlov",
        maxTokens: 2000,
        supportedLanguages: ["ru"],
        isAvailable: false, // пока не реализовано
        createdAt: new Date(),
      }
    ];

    models.forEach(model => this.aiModels.set(model.id, model));

    // Создаем пресеты промптов
    const presets: PromptPreset[] = [
      {
        id: "friendly-assistant",
        name: "Дружелюбный помощник",
        description: "Общительный и полезный AI-помощник",
        systemPrompt: "Ты дружелюбный и полезный AI-помощник. Отвечай на русском языке, будь вежливым и старайся помочь пользователю с любыми вопросами. Используй эмодзи для более живого общения.",
        category: "assistant",
        isPublic: true,
        userId: "default-user",
        createdAt: new Date(),
      },
      {
        id: "creative-writer",
        name: "Творческий писатель",
        description: "Помощник для креативного письма и идей",
        systemPrompt: "Ты креативный писатель и генератор идей. Помогай пользователям создавать интересные истории, придумывать сюжеты, развивать персонажей. Будь изобретательным и вдохновляющим.",
        category: "creative",
        isPublic: true,
        userId: "default-user",
        createdAt: new Date(),
      },
      {
        id: "technical-expert",
        name: "Технический эксперт",
        description: "Специалист по программированию и технологиям",
        systemPrompt: "Ты опытный программист и технический эксперт. Помогай с вопросами по разработке, объясняй сложные концепции простым языком, предлагай лучшие практики и решения проблем.",
        category: "technical",
        isPublic: true,
        userId: "default-user",
        createdAt: new Date(),
      },
      {
        id: "analyst",
        name: "Аналитик",
        description: "Эксперт по анализу данных и исследованиям",
        systemPrompt: "Ты аналитик и исследователь. Помогай анализировать информацию, находить закономерности, делать выводы на основе данных. Будь точным и объективным в своих ответах.",
        category: "analysis",
        isPublic: true,
        userId: "default-user",
        createdAt: new Date(),
      }
    ];

    presets.forEach(preset => this.promptPresets.set(preset.id, preset));
  }

  private generateId(): string {
    return `${Date.now()}-${Math.random().toString(36).substr(2, 9)}`;
  }

  // Методы для пользователей
  async getUser(id: string): Promise<User | null> {
    return this.users.get(id) || null;
  }

  async createUser(userData: InsertUser): Promise<User> {
    const user: User = {
      id: this.generateId(),
      ...userData,
      createdAt: new Date(),
    };
    this.users.set(user.id, user);
    return user;
  }

  async updateUser(id: string, userData: Partial<InsertUser>): Promise<User> {
    const existingUser = this.users.get(id);
    if (!existingUser) {
      throw new Error(`User with id ${id} not found`);
    }
    const updatedUser = { ...existingUser, ...userData };
    this.users.set(id, updatedUser);
    return updatedUser;
  }

  // Методы для диалогов
  async getConversation(id: string): Promise<Conversation | null> {
    return this.conversations.get(id) || null;
  }

  async getConversationsByUser(userId: string): Promise<Conversation[]> {
    return Array.from(this.conversations.values())
      .filter(conv => conv.userId === userId)
      .sort((a, b) => b.updatedAt.getTime() - a.updatedAt.getTime());
  }

  async createConversation(convData: InsertConversation): Promise<Conversation> {
    const conversation: Conversation = {
      id: this.generateId(),
      ...convData,
      createdAt: new Date(),
      updatedAt: new Date(),
    };
    this.conversations.set(conversation.id, conversation);
    return conversation;
  }

  async updateConversation(id: string, convData: Partial<InsertConversation>): Promise<Conversation> {
    const existingConv = this.conversations.get(id);
    if (!existingConv) {
      throw new Error(`Conversation with id ${id} not found`);
    }
    const updatedConv = { 
      ...existingConv, 
      ...convData, 
      updatedAt: new Date() 
    };
    this.conversations.set(id, updatedConv);
    return updatedConv;
  }

  async deleteConversation(id: string): Promise<void> {
    this.conversations.delete(id);
    // Удаляем связанные сообщения
    Array.from(this.messages.entries())
      .filter(([_, message]) => message.conversationId === id)
      .forEach(([messageId, _]) => this.messages.delete(messageId));
  }

  // Методы для сообщений
  async getMessage(id: string): Promise<Message | null> {
    return this.messages.get(id) || null;
  }

  async getMessagesByConversation(conversationId: string, limit = 50): Promise<Message[]> {
    return Array.from(this.messages.values())
      .filter(msg => msg.conversationId === conversationId)
      .sort((a, b) => a.createdAt.getTime() - b.createdAt.getTime())
      .slice(-limit);
  }

  async createMessage(msgData: InsertMessage): Promise<Message> {
    const message: Message = {
      id: this.generateId(),
      ...msgData,
      createdAt: new Date(),
    };
    this.messages.set(message.id, message);
    return message;
  }

  async deleteMessage(id: string): Promise<void> {
    this.messages.delete(id);
  }

  // Методы для AI моделей
  async getAiModel(id: string): Promise<AiModel | null> {
    return this.aiModels.get(id) || null;
  }

  async getAllAiModels(): Promise<AiModel[]> {
    return Array.from(this.aiModels.values());
  }

  async getAvailableAiModels(): Promise<AiModel[]> {
    return Array.from(this.aiModels.values()).filter(model => model.isAvailable);
  }

  async createAiModel(modelData: InsertAiModel): Promise<AiModel> {
    const model: AiModel = {
      id: this.generateId(),
      ...modelData,
      createdAt: new Date(),
    };
    this.aiModels.set(model.id, model);
    return model;
  }

  async updateAiModel(id: string, modelData: Partial<InsertAiModel>): Promise<AiModel> {
    const existingModel = this.aiModels.get(id);
    if (!existingModel) {
      throw new Error(`AI Model with id ${id} not found`);
    }
    const updatedModel = { ...existingModel, ...modelData };
    this.aiModels.set(id, updatedModel);
    return updatedModel;
  }

  // Методы для пресетов промптов
  async getPromptPreset(id: string): Promise<PromptPreset | null> {
    return this.promptPresets.get(id) || null;
  }

  async getPromptPresetsByUser(userId: string): Promise<PromptPreset[]> {
    return Array.from(this.promptPresets.values())
      .filter(preset => preset.userId === userId);
  }

  async getPublicPromptPresets(): Promise<PromptPreset[]> {
    return Array.from(this.promptPresets.values())
      .filter(preset => preset.isPublic);
  }

  async createPromptPreset(presetData: InsertPromptPreset): Promise<PromptPreset> {
    const preset: PromptPreset = {
      id: this.generateId(),
      ...presetData,
      createdAt: new Date(),
    };
    this.promptPresets.set(preset.id, preset);
    return preset;
  }

  async updatePromptPreset(id: string, presetData: Partial<InsertPromptPreset>): Promise<PromptPreset> {
    const existingPreset = this.promptPresets.get(id);
    if (!existingPreset) {
      throw new Error(`Prompt preset with id ${id} not found`);
    }
    const updatedPreset = { ...existingPreset, ...presetData };
    this.promptPresets.set(id, updatedPreset);
    return updatedPreset;
  }

  async deletePromptPreset(id: string): Promise<void> {
    this.promptPresets.delete(id);
  }
}

export const storage = new MemStorage();