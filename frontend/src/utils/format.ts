export function formatMoney(value: number | null | undefined): string {
  if (value === null || value === undefined) return '—';
  return `${value.toLocaleString('uk-UA')} ₴`;
}

export function wearColor(percent: number): string {
  if (percent >= 80) return '#e5484d';
  if (percent >= 50) return '#e8930c';
  return '#1e9e6a';
}

export function errorMessage(err: unknown): string {
  const anyErr = err as { response?: { data?: { detail?: string } }; message?: string };
  if (anyErr?.response?.data?.detail) return anyErr.response.data.detail;
  if (anyErr?.message) return anyErr.message;
  return 'Сталася помилка';
}

export function todayISO(): string {
  return new Date().toISOString().slice(0, 10);
}
