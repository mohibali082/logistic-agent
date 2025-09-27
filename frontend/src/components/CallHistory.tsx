import { useEffect, useState } from "react";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Collapsible, CollapsibleContent, CollapsibleTrigger } from "@/components/ui/collapsible";
import { History, ChevronDown, ChevronRight, Calendar, Clock, User, Phone, AlertTriangle, Shield } from "lucide-react";

import { api } from "@/lib/api";

interface CallHistoryProps {
  refreshTrigger?: number;
}

export function CallHistory({ refreshTrigger }: CallHistoryProps) {
  const [expandedCall, setExpandedCall] = useState<string | null>(null);
  const [calls, setCalls] = useState<any[]>([]);

  useEffect(() => {
    (async () => {
      try {
        const items = await api.getHistory();
        setCalls(items);
      } catch (e) {
        setCalls([]);
      }
    })();
  }, [refreshTrigger]);

  const getStatusColor = (status: string) => {
    switch (status) {
      case "completed":
        return "bg-success text-success-foreground";
      case "failed":
        return "bg-destructive text-destructive-foreground";
      case "in-progress":
        return "bg-warning text-warning-foreground";
      default:
        return "bg-muted text-muted-foreground";
    }
  };

  const getScenarioColor = (scenarioType: string) => {
    switch (scenarioType) {
      case "emergency-protocol":
        return "bg-red-100 text-red-800 border-red-300";
      case "driver-checkin":
        return "bg-blue-100 text-blue-800 border-blue-300";
      default:
        return "bg-gray-100 text-gray-800 border-gray-300";
    }
  };

  const getScenarioName = (scenarioType: string) => {
    switch (scenarioType) {
      case "emergency-protocol":
        return "Emergency";
      case "driver-checkin":
        return "Check-in";
      default:
        return "General";
    }
  };

  const formatSummaryKey = (key: string) => {
    const keyMappings: { [key: string]: string } = {
      "call_outcome": "Call Outcome",
      "driver_status": "Driver Status", 
      "current_location": "Current Location",
      "eta": "Estimated Arrival",
      "emergency_type": "Emergency Type",
      "emergency_location": "Emergency Location",
      "escalation_status": "Escalation Status",
      "emergency_details": "Emergency Details",
      "driver_safety_status": "Driver Safety",
      "confirmation": "Confirmation",
      "notes": "Additional Notes"
    };
    return keyMappings[key] || key.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase());
  };

  const formatSummaryValue = (key: string, value: any) => {
    if (value === null || value === undefined || value === "") {
      return null;
    }
    
    // Special formatting for different types of values
    if (key === "eta" && value) {
      return `📅 ${value}`;
    }
    if (key === "current_location" && value) {
      return `📍 ${value}`;
    }
    if (key === "emergency_type" && value) {
      return `🚨 ${value}`;
    }
    if (key === "driver_status") {
      const statusEmoji = {
        "Driving": "🚛",
        "Delayed": "⏱️", 
        "Arrived": "✅",
        "Emergency": "🚨"
      }[value] || "ℹ️";
      return `${statusEmoji} ${value}`;
    }
    if (key === "call_outcome") {
      const outcomeEmoji = {
        "In-Transit Update": "🚛",
        "Arrival Confirmation": "✅",
        "Emergency Detected": "🚨"
      }[value] || "📞";
      return `${outcomeEmoji} ${value}`;
    }
    
    return value;
  };

  return (
    <Card>
      <CardHeader>
        <CardTitle className="flex items-center gap-2">
          <History className="h-5 w-5 text-primary" />
          Call History
        </CardTitle>
        <CardDescription>
          Review past calls, transcripts, and extracted data
        </CardDescription>
      </CardHeader>
      <CardContent className="space-y-4">
        {calls.map((call) => (
          <Collapsible
            key={call.id}
            open={expandedCall === call.id}
            onOpenChange={(open) => setExpandedCall(open ? call.id : null)}
          >
            <CollapsibleTrigger asChild>
              <Button variant="ghost" className="w-full justify-between p-4 h-auto">
                <div className="flex items-center gap-3 text-left">
                  <div className="flex flex-col">
                    <div className="flex items-center gap-2 flex-wrap">
                      <User className="h-4 w-4" />
                      <span className="font-medium">{call.driverName}</span>
                      <Badge className={getStatusColor(call.status)}>
                        {call.status}
                      </Badge>
                      <Badge variant="outline" className={getScenarioColor(call.scenarioType)}>
                        {call.scenarioType === "emergency-protocol" && <AlertTriangle className="h-3 w-3 mr-1" />}
                        {call.scenarioType === "driver-checkin" && <Shield className="h-3 w-3 mr-1" />}
                        {getScenarioName(call.scenarioType)}
                      </Badge>
                      {call.emergencyDetected && (
                        <Badge variant="destructive">
                          <AlertTriangle className="h-3 w-3 mr-1" />
                          Emergency
                        </Badge>
                      )}
                    </div>
                    <div className="flex items-center gap-4 text-sm text-muted-foreground mt-1">
                      <span className="flex items-center gap-1">
                        <Phone className="h-3 w-3" />
                        {call.phoneNumber}
                      </span>
                      <span className="flex items-center gap-1">
                        <Calendar className="h-3 w-3" />
                        {call.timestamp}
                      </span>
                      <span className="flex items-center gap-1">
                        <Clock className="h-3 w-3" />
                        {call.durationSeconds ? Math.round(call.durationSeconds / 60) + "m" : "-"}
                      </span>
                    </div>
                  </div>
                </div>
                {expandedCall === call.id ? (
                  <ChevronDown className="h-4 w-4" />
                ) : (
                  <ChevronRight className="h-4 w-4" />
                )}
              </Button>
            </CollapsibleTrigger>
            <CollapsibleContent className="px-4 pb-4">
              <div className="space-y-4 border-l-2 border-muted pl-4 ml-2">
                <div>
                  <h4 className="font-medium mb-2">Call Summary</h4>
                  <div className="space-y-3 text-sm">
                    {call.summary && Object.entries(call.summary).map(([key, value]) => {
                      const formattedKey = formatSummaryKey(key);
                      const formattedValue = formatSummaryValue(key, value);
                      return (
                        <div key={key} className="flex flex-col space-y-1">
                          <span className="text-muted-foreground font-medium uppercase text-xs tracking-wide">
                            {formattedKey}
                          </span>
                          <span className="font-medium text-foreground pl-2 border-l-2 border-blue-200">
                            {formattedValue || "Not specified"}
                          </span>
                        </div>
                      );
                    })}
                  </div>
                </div>
                <div>
                  <h4 className="font-medium mb-2">Full Transcript</h4>
                  <div className="bg-muted p-3 rounded-md text-sm">
                    {call.transcript}
                  </div>
                </div>
              </div>
            </CollapsibleContent>
          </Collapsible>
        ))}
      </CardContent>
    </Card>
  );
}