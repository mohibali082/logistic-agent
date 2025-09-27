import { useEffect, useState } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Textarea } from "@/components/ui/textarea";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { useToast } from "@/hooks/use-toast";
import { Save, Bot } from "lucide-react";
import { api } from "@/lib/api";

export function AgentConfiguration() {
  const [prompt, setPrompt] = useState("");
  const [isLoading, setIsLoading] = useState(false);
  const { toast } = useToast();

  useEffect(() => {
    (async () => {
      try {
        const cfg = await api.getConfig();
        setPrompt(cfg.prompt || "");
      } catch (e) {
        // ignore initial load errors
      }
    })();
  }, []);

  const handleSave = async () => {
    setIsLoading(true);
    try {
      await api.updateConfig(prompt);
      toast({
        title: "Configuration Saved",
        description: "Agent prompt and logic have been updated successfully.",
      });
    } catch (error) {
      toast({
        title: "Error",
        description: "Failed to save configuration. Please try again.",
        variant: "destructive",
      });
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <Bot className="h-5 w-5 text-primary" />
          Agent Configuration
        </CardTitle>
        <CardDescription>
          Configure the AI agent's conversation prompts and logic
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        <div>
          <Label htmlFor="agent-prompt">Agent Prompt</Label>
          <Textarea
            id="agent-prompt"
            placeholder="Enter the prompt that will guide your AI agent's conversations..."
            value={prompt}
            onChange={(e) => setPrompt(e.target.value)}
            className="mt-1 min-h-[120px]"
          />
        </div>
        <Button onClick={handleSave} disabled={isLoading} className="w-full">
          <Save className="mr-2 h-4 w-4" />
          {isLoading ? "Saving..." : "Save Configuration"}
        </Button>
      </CardContent>
    </Card>
  );
}