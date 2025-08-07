export default function ConversationsPage() {
  return (
    <div className="flex flex-col h-full bg-white dark:bg-gray-900">
      <div className="flex items-center justify-between p-4 border-b border-gray-200 dark:border-gray-700">
        <h2 className="text-xl font-semibold text-gray-900 dark:text-white">
          История диалогов
        </h2>
      </div>
      
      <div className="flex-1 flex items-center justify-center">
        <div className="text-center">
          <div className="text-6xl mb-4">📚</div>
          <h3 className="text-xl font-semibold text-gray-900 dark:text-white mb-2">
            История диалогов
          </h3>
          <p className="text-gray-600 dark:text-gray-400">
            Здесь будут отображаться ваши предыдущие диалоги с AI
          </p>
        </div>
      </div>
    </div>
  );
}