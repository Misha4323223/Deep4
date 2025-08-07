export default function ModelsPage() {
  return (
    <div className="flex flex-col h-full bg-white dark:bg-gray-900">
      <div className="flex items-center justify-between p-4 border-b border-gray-200 dark:border-gray-700">
        <h2 className="text-xl font-semibold text-gray-900 dark:text-white">
          AI Модели
        </h2>
      </div>
      
      <div className="flex-1 p-6">
        <div className="grid gap-4">
          <div className="bg-gray-50 dark:bg-gray-800 rounded-lg p-4 border border-gray-200 dark:border-gray-700">
            <h3 className="text-lg font-medium text-gray-900 dark:text-white mb-2">
              DeepPavlov RuBERT
            </h3>
            <p className="text-gray-600 dark:text-gray-400 mb-2">
              Русскоязычная модель для диалогов на основе BERT
            </p>
            <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-800 dark:bg-green-900 dark:text-green-300">
              Активна
            </span>
          </div>
          
          <div className="bg-gray-50 dark:bg-gray-800 rounded-lg p-4 border border-gray-200 dark:border-gray-700">
            <h3 className="text-lg font-medium text-gray-900 dark:text-white mb-2">
              OpenAI GPT-4
            </h3>
            <p className="text-gray-600 dark:text-gray-400 mb-2">
              Продвинутая языковая модель OpenAI (требует API ключ)
            </p>
            <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium bg-gray-100 text-gray-800 dark:bg-gray-800 dark:text-gray-300">
              Недоступна
            </span>
          </div>
        </div>
      </div>
    </div>
  );
}