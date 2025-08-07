import { Route, Switch } from "wouter";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { Toaster } from "@/components/ui/toaster";
import ChatPage from "./pages/ChatPage";
import ConversationsPage from "./pages/ConversationsPage";
import ModelsPage from "./pages/ModelsPage";
import { ThemeProvider } from "@/components/ThemeProvider";
import Sidebar from "@/components/Sidebar";

const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      retry: 1,
      refetchOnWindowFocus: false,
    },
  },
});

function App() {
  return (
    <ThemeProvider defaultTheme="light" storageKey="ai-chat-theme">
      <QueryClientProvider client={queryClient}>
        <div className="flex h-screen bg-gray-50 dark:bg-gray-900">
          <Sidebar />
          
          <main className="flex-1 flex flex-col overflow-hidden">
            <Switch>
              <Route path="/" component={ChatPage} />
              <Route path="/chat" component={ChatPage} />
              <Route path="/chat/:id" component={ChatPage} />
              <Route path="/conversations" component={ConversationsPage} />
              <Route path="/models" component={ModelsPage} />
              <Route>
                {() => <div className="flex-1 flex items-center justify-center text-gray-500">404 - Страница не найдена</div>}
              </Route>
            </Switch>
          </main>
        </div>
        <Toaster />
      </QueryClientProvider>
    </ThemeProvider>
  );
}

export default App;