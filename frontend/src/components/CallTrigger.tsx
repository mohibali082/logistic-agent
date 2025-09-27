import { useEffect, useState } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from "@/components/ui/select";
import { useToast } from "@/hooks/use-toast";
import { Phone, User, Package, AlertTriangle } from "lucide-react";
import { api } from "@/lib/api";

interface CallTriggerProps {
  onCallInitiated?: () => void;
}

export function CallTrigger({ onCallInitiated }: CallTriggerProps) {
  const [formData, setFormData] = useState({
    driverName: "",
    phoneNumber: "",
    loadNumber: "",
    scenarioType: "driver-checkin",
  });
  const [scenarios, setScenarios] = useState<any[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const { toast } = useToast();

  useEffect(() => {
    (async () => {
      try {
        const items = await api.getScenarios();
        setScenarios(items);
      } catch (e) {
        setScenarios([]);
      }
    })();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!formData.driverName || !formData.phoneNumber || !formData.loadNumber) {
      toast({
        title: "Missing Information",
        description: "Please fill in all fields before starting the call.",
        variant: "destructive",
      });
      return;
    }

    setIsLoading(true);
    try {
      await api.triggerCall({
        driverName: formData.driverName,
        phoneNumber: formData.phoneNumber,
        loadNumber: formData.loadNumber,
        scenarioType: formData.scenarioType,
      });
      const scenarioName = scenarios.find(s => s.id === formData.scenarioType)?.name || "call";
      toast({
        title: "Call Initiated",
        description: `Starting ${scenarioName.toLowerCase()} to ${formData.driverName}`,
      });
      // Reset form
      setFormData({ 
        driverName: "", 
        phoneNumber: "", 
        loadNumber: "", 
        scenarioType: "driver-checkin" 
      });
      // Notify parent to refresh call history
      onCallInitiated?.();
    } catch (error) {
      toast({
        title: "Call Failed",
        description: "Failed to initiate the call. Please try again.",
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
          <Phone className="h-5 w-5 text-primary" />
          Start Test Call
        </CardTitle>
        <CardDescription>
          Enter driver information to trigger an AI voice call
        </CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <Label htmlFor="driver-name" className="flex items-center gap-2">
              <User className="h-4 w-4" />
              Driver Name
            </Label>
            <Input
              id="driver-name"
              placeholder="Enter driver's full name"
              value={formData.driverName}
              onChange={(e) => setFormData({ ...formData, driverName: e.target.value })}
              className="mt-1"
            />
          </div>
          <div>
            <Label htmlFor="phone-number" className="flex items-center gap-2">
              <Phone className="h-4 w-4" />
              Phone Number
            </Label>
            <Input
              id="phone-number"
              placeholder="+1 (555) 123-4567"
              value={formData.phoneNumber}
              onChange={(e) => setFormData({ ...formData, phoneNumber: e.target.value })}
              className="mt-1"
            />
          </div>
          <div>
            <Label htmlFor="load-number" className="flex items-center gap-2">
              <Package className="h-4 w-4" />
              Load Number
            </Label>
            <Input
              id="load-number"
              placeholder="Enter load reference number"
              value={formData.loadNumber}
              onChange={(e) => setFormData({ ...formData, loadNumber: e.target.value })}
              className="mt-1"
            />
          </div>
          <div>
            <Label htmlFor="scenario-type" className="flex items-center gap-2">
              <AlertTriangle className="h-4 w-4" />
              Call Scenario
            </Label>
            <Select
              value={formData.scenarioType}
              onValueChange={(value) => setFormData({ ...formData, scenarioType: value })}
            >
              <SelectTrigger className="mt-1">
                <SelectValue placeholder="Select scenario type" />
              </SelectTrigger>
              <SelectContent>
                {scenarios.map((scenario) => (
                  <SelectItem key={scenario.id} value={scenario.id}>
                    {scenario.name}
                  </SelectItem>
                ))}
              </SelectContent>
            </Select>
          </div>
          <Button type="submit" disabled={isLoading} className="w-full">
            <Phone className="mr-2 h-4 w-4" />
            {isLoading ? "Initiating Call..." : "Start Test Call"}
          </Button>
        </form>
      </CardContent>
    </Card>
  );
}