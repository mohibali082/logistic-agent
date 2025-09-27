import { useState } from "react";
import { AgentConfiguration } from "@/components/AgentConfiguration";
import { CallTrigger } from "@/components/CallTrigger";
import { CallHistory } from "@/components/CallHistory";

export default function Dashboard() {
  const [refreshTrigger, setRefreshTrigger] = useState(0);

  const handleCallInitiated = () => {
    setRefreshTrigger(prev => prev + 1);
  };

  return (
    <div className="min-h-screen bg-background">
      <div className="container mx-auto p-6">
        <header className="mb-8">
          <h1 className="text-3xl font-bold text-foreground mb-2">
            AI Voice Agent Dashboard
          </h1>
          <p className="text-muted-foreground">
            Configure, test, and review your AI voice agent calls
          </p>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mb-8">
          <AgentConfiguration />
          <CallTrigger onCallInitiated={handleCallInitiated} />
        </div>

        <div className="w-full">
          <CallHistory refreshTrigger={refreshTrigger} />
        </div>
      </div>
    </div>
  );
}