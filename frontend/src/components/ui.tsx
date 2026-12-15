import { useEffect, type ReactNode } from 'react';

export const statusMeta: Record<string, { label: string; cls: string }> = {
  ACTIVE: { label: 'Активне', cls: 'badge-green' },
  IN_REPAIR: { label: 'На ремонті', cls: 'badge-orange' },
  TRANSFERRED: { label: 'Передано', cls: 'badge-blue' },
  WRITTEN_OFF: { label: 'Списано', cls: 'badge-red' },
  LOST: { label: 'Втрачено', cls: 'badge-gray' },
};

export const conditionMeta: Record<string, { label: string; cls: string }> = {
  NEW: { label: 'Новий', cls: 'badge-green' },
  GOOD: { label: 'Добрий', cls: 'badge-blue' },
  SATISFACTORY: { label: 'Задовільний', cls: 'badge-orange' },
  POOR: { label: 'Поганий', cls: 'badge-red' },
  BAD: { label: 'Непридатний', cls: 'badge-red' },
};

export function StatusBadge({ value }: { value: string }) {
  const meta = statusMeta[value] || { label: value, cls: 'badge-gray' };
  return <span className={`badge ${meta.cls}`}>{meta.label}</span>;
}

export function ConditionBadge({ value }: { value: string }) {
  const meta = conditionMeta[value] || { label: value, cls: 'badge-gray' };
  return <span className={`badge ${meta.cls}`}>{meta.label}</span>;
}

export function Spinner() {
  return (
    <div className="spinner-wrap">
      <div className="spinner" />
    </div>
  );
}

export function EmptyState({ title, hint }: { title: string; hint?: string }) {
  return (
    <div className="empty-state">
      <div className="empty-icon">▤</div>
      <h3>{title}</h3>
      {hint && <p>{hint}</p>}
    </div>
  );
}

export function Field({ label, children }: { label: string; children: ReactNode }) {
  return (
    <label className="field">
      <span className="field-label">{label}</span>
      {children}
    </label>
  );
}

export function Modal({
  title,
  onClose,
  children,
  wide,
}: {
  title: string;
  onClose: () => void;
  children: ReactNode;
  wide?: boolean;
}) {
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onClose();
    };
    window.addEventListener('keydown', onKey);
    return () => window.removeEventListener('keydown', onKey);
  }, [onClose]);

  return (
    <div className="modal-overlay" onMouseDown={(e) => { if (e.target === e.currentTarget) onClose(); }}>
      <div className={`modal${wide ? ' modal-wide' : ''}`}>
        <div className="modal-head">
          <h2>{title}</h2>
          <button className="modal-close" onClick={onClose} aria-label="Закрити">×</button>
        </div>
        <div className="modal-body">{children}</div>
      </div>
    </div>
  );
}

export function ConfirmDialog({
  title,
  message,
  confirmText = 'Видалити',
  busy,
  onConfirm,
  onCancel,
}: {
  title: string;
  message: string;
  confirmText?: string;
  busy?: boolean;
  onConfirm: () => void;
  onCancel: () => void;
}) {
  return (
    <Modal title={title} onClose={onCancel}>
      <p className="confirm-text">{message}</p>
      <div className="modal-actions">
        <button className="btn btn-secondary" onClick={onCancel}>Скасувати</button>
        <button className="btn btn-danger" onClick={onConfirm} disabled={busy}>
          {busy ? 'Виконується…' : confirmText}
        </button>
      </div>
    </Modal>
  );
}

export function PageHeader({
  title,
  desc,
  children,
}: {
  title: string;
  desc?: string;
  children?: ReactNode;
}) {
  return (
    <div className="page-header">
      <div>
        <h1>{title}</h1>
        {desc && <p className="desc">{desc}</p>}
      </div>
      {children && <div className="actions">{children}</div>}
    </div>
  );
}
