import { useEffect, useState } from 'react';
import { movementsApi, assetsApi, departmentsApi, employeesApi } from '../services/api';
import type { Movement, Asset, Department, Employee } from '../types';
import { useToast } from '../components/Toast';
import { Spinner, EmptyState, Modal, Field, PageHeader } from '../components/ui';
import { errorMessage, todayISO } from '../utils/format';

interface MovForm {
  asset_id: string;
  from_location: string;
  to_location: string;
  to_department_id: string;
  responsible_employee_id: string;
  movement_date: string;
  reason: string;
}

const emptyForm: MovForm = {
  asset_id: '',
  from_location: '',
  to_location: '',
  to_department_id: '',
  responsible_employee_id: '',
  movement_date: todayISO(),
  reason: '',
};

export default function MovementsPage() {
  const toast = useToast();
  const [movements, setMovements] = useState<Movement[]>([]);
  const [assets, setAssets] = useState<Asset[]>([]);
  const [departments, setDepartments] = useState<Department[]>([]);
  const [employees, setEmployees] = useState<Employee[]>([]);
  const [loading, setLoading] = useState(true);
  const [query, setQuery] = useState('');

  const [modalOpen, setModalOpen] = useState(false);
  const [form, setForm] = useState<MovForm>(emptyForm);
  const [saving, setSaving] = useState(false);

  const load = () => movementsApi.getAll().then((res) => setMovements(res.data));

  useEffect(() => {
    setLoading(true);
    Promise.all([
      load(),
      assetsApi.getAll().then((res) => setAssets(res.data)),
      departmentsApi.getAll().then((res) => setDepartments(res.data)),
      employeesApi.getAll().then((res) => setEmployees(res.data)),
    ]).finally(() => setLoading(false));
  }, []);

  const assetName = (id: string) => assets.find((a) => a.id === id)?.name || '—';
  const set = (patch: Partial<MovForm>) => setForm((f) => ({ ...f, ...patch }));

  const filtered = movements.filter((m) => {
    if (!query) return true;
    const q = query.toLowerCase();
    return (
      assetName(m.asset_id).toLowerCase().includes(q) ||
      m.from_location.toLowerCase().includes(q) ||
      m.to_location.toLowerCase().includes(q)
    );
  });

  const openCreate = () => {
    setForm({ ...emptyForm, movement_date: todayISO() });
    setModalOpen(true);
  };

  const onAssetChange = (assetId: string) => {
    const asset = assets.find((a) => a.id === assetId);
    setForm((f) => ({
      ...f,
      asset_id: assetId,
      from_location: asset?.location || '',
    }));
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    const asset = assets.find((a) => a.id === form.asset_id);
    setSaving(true);
    try {
      await movementsApi.create({
        asset_id: form.asset_id,
        from_location: form.from_location,
        to_location: form.to_location,
        from_department_id: asset?.department_id || null,
        to_department_id: form.to_department_id || null,
        responsible_employee_id: form.responsible_employee_id || null,
        movement_date: form.movement_date,
        reason: form.reason,
      });
      toast.push('Переміщення зареєстровано, місцезнаходження майна оновлено', 'success');
      setModalOpen(false);
      await Promise.all([load(), assetsApi.getAll().then((res) => setAssets(res.data))]);
    } catch (err) {
      toast.push(errorMessage(err), 'error');
    } finally {
      setSaving(false);
    }
  };

  return (
    <div>
      <PageHeader title="Рух майна" desc={`Записів: ${movements.length}`}>
        <button className="btn btn-success" onClick={openCreate}>+ Зареєструвати переміщення</button>
      </PageHeader>

      <div className="filters-card">
        <div className="filter-item search">
          <label>Пошук</label>
          <input type="text" placeholder="Майно або місце…" value={query} onChange={(e) => setQuery(e.target.value)} />
        </div>
      </div>

      <div className="card">
        {loading ? (
          <Spinner />
        ) : filtered.length === 0 ? (
          <EmptyState title="Переміщень не знайдено" />
        ) : (
          <div className="table-container">
            <table>
              <thead>
                <tr><th>Дата</th><th>Майно</th><th>Звідки</th><th>Куди</th><th className="wrap">Причина</th></tr>
              </thead>
              <tbody>
                {filtered.map((m) => (
                  <tr key={m.id}>
                    <td>{m.movement_date}</td>
                    <td>{assetName(m.asset_id)}</td>
                    <td>{m.from_location}</td>
                    <td><b>{m.to_location}</b></td>
                    <td className="wrap">{m.reason || '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {modalOpen && (
        <Modal title="Зареєструвати переміщення" onClose={() => setModalOpen(false)}>
          <form onSubmit={handleSave}>
            <Field label="Майно">
              <select value={form.asset_id} onChange={(e) => onAssetChange(e.target.value)} required>
                <option value="">Оберіть…</option>
                {assets.filter((a) => a.status === 'ACTIVE').map((a) => (
                  <option key={a.id} value={a.id}>{a.name} ({a.inventory_number})</option>
                ))}
              </select>
            </Field>
            <div className="form-row">
              <Field label="Звідки">
                <input value={form.from_location} onChange={(e) => set({ from_location: e.target.value })} required />
              </Field>
              <Field label="Куди">
                <input value={form.to_location} onChange={(e) => set({ to_location: e.target.value })} required />
              </Field>
            </div>
            <div className="form-row">
              <Field label="Новий підрозділ">
                <select value={form.to_department_id} onChange={(e) => set({ to_department_id: e.target.value })}>
                  <option value="">Без змін</option>
                  {departments.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
                </select>
              </Field>
              <Field label="Дата">
                <input type="date" value={form.movement_date} onChange={(e) => set({ movement_date: e.target.value })} required />
              </Field>
            </div>
            <Field label="Відповідальна особа">
              <select value={form.responsible_employee_id} onChange={(e) => set({ responsible_employee_id: e.target.value })}>
                <option value="">Без змін</option>
                {employees.map((emp) => <option key={emp.id} value={emp.id}>{emp.full_name}</option>)}
              </select>
            </Field>
            <Field label="Причина">
              <textarea value={form.reason} onChange={(e) => set({ reason: e.target.value })} placeholder="Наприклад: переїзд відділу" />
            </Field>
            <div className="modal-actions">
              <button type="button" className="btn btn-secondary" onClick={() => setModalOpen(false)}>Скасувати</button>
              <button type="submit" className="btn btn-success" disabled={saving}>{saving ? 'Збереження…' : 'Зареєструвати'}</button>
            </div>
          </form>
        </Modal>
      )}
    </div>
  );
}
