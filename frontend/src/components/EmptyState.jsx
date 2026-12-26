import React from "react";
import { Inbox } from "lucide-react";

export default function EmptyState({ message = "No data for this period" }) {
  return (
    <div className="empty-state">
      <Inbox size={24} />
      <span>{message}</span>
    </div>
  );
}
