import { useState, useCallback } from 'react';
import type { ChecklistItemType } from '../types';
import { api } from '../services/api';
import toast from 'react-hot-toast';

export const useChecklist = (sessionId: string | null) => {
  const [checklist, setChecklist] = useState<ChecklistItemType[]>([]);
  const [progress, setProgress] = useState<any>(null);
  const [isChecklistLoading, setIsChecklistLoading] = useState(false);

  const loadChecklist = useCallback(async () => {
    if (!sessionId) return;
    setIsChecklistLoading(true);
    try {
      const items = await api.getChecklist(sessionId);
      setChecklist(items);
      const prog = await api.getProgress(sessionId);
      setProgress(prog);
    } catch (error) {
      console.error("Error loading checklist", error);
    } finally {
      setIsChecklistLoading(false);
    }
  }, [sessionId]);

  const updateItem = async (itemId: string, status: string) => {
    if (!sessionId) return;
    try {
      await api.updateChecklistItem(sessionId, itemId, status);
      toast.success(`Task ${itemId} marked as ${status}`);
      await loadChecklist(); // Reload to get updated progress
    } catch (error) {
      console.error("Error updating checklist item", error);
    }
  };

  return { checklist, progress, isChecklistLoading, loadChecklist, updateItem };
};
