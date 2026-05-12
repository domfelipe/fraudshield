import { useQuery, useQueryClient } from '@tanstack/react-query';
import { listAlerts, getAlert, decideAlert, type AlertFilters, type AlertDetail, type AlertDecisionRequest } from '../api/client';

export function useAlertQueue(filters: AlertFilters = {}) {
  return useQuery({
    queryKey: ['alerts', filters],
    queryFn: () => listAlerts({ limit: 50, ...filters }),
    refetchInterval: 30000,
  });
}

export function useAlertDetail(id: string | null) {
  return useQuery({
    queryKey: ['alert', id],
    queryFn: () => getAlert(id!),
    enabled: !!id,
  });
}

export function useDecideAlert() {
  const qc = useQueryClient();
  return {
    mutate: async (id: string, data: AlertDecisionRequest) => {
      const result = await decideAlert(id, data);
      qc.invalidateQueries({ queryKey: ['alerts'] });
      qc.invalidateQueries({ queryKey: ['alert', id] });
      return result;
    },
  };
}
