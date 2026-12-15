import { useEffect, useState } from 'react';
import { employeesApi, departmentsApi } from '../services/api';
import type { Employee, Department } from '../types';
import { useToast } from '../components/Toast';
import { Spinner, EmptyState, Modal, ConfirmDialog, Field, PageHeader } from '../components/ui';
import { errorMessage } from '../utils/format';

interface EmpForm {
  full_name: string;
  position: string;
  department_id: string;
  phone: string;
  email: string;
  employment_status: string;
}

const emptyForm: EmpForm = {
  full_name: '',
  position: '',
  department_id: '',
  phone: '',
  email: '',
  employment_status: 'ACTIVE',
};

export default function EmployeesPage() {
  const toast = useToast();
  const [employees, setEmployees] = useState<Employee[]>([]);
  const [departments, setDepartments] = useState<Department[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [filterDept, setFilterDept] = useState('');

  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState<Employee | null>(null);
  const [form, setForm] = useState<EmpForm>(emptyForm);
  const [saving, setSaving] = useState(false);
  const [deleting, setDeleting] = useState<Employee | null>(null);
  const [busyDelete, setBusyDelete] = useState(false);

  const load = () => {
    const params: Record<string, string> = {};
    if (search) params.search = search;
    if (filterDept) params.department_id = filterDept;
    return employeesApi.getAll(params).then((res) => setEmployees(res.data));
  };

  useEffect(() => {
    setLoading(true);
    Promise.all([
      load(),
      departmentsApi.getAll().then((res) => setDepartments(res.data)),
    ]).finally(() => setLoading(false));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [search, filterDept]);

  const deptName = (id: string) => departments.find((d) => d.id === id)?.name || '—';
  const set = (patch: Partial<EmpForm>) => setForm((f) => ({ ...f, ...patch }));

  const openCreate = () => {
    setEditing(null);
    setForm(emptyForm);
    setModalOpen(true);
  };

  const openEdit = (e: Employee) => {
    setEditing(e);
    setForm({
      full_name: e.full_name,
      position: e.position,
      department_id: e.department_id,
      phone: e.phone || '',
      email: e.email || '',
      employment_status: e.employment_status,
    });
    setModalOpen(true);
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      if (editing) {
        await employeesApi.update(editing.id, form);
        toast.push('Працівника оновлено', 'success');
      } else {
        await employeesApi.create(form);
        toast.push('Працівника додано', 'success');
      }
      setModalOpen(false);
      await load();
    } catch (err) {
      toast.push(errorMessage(err), 'error');
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async () => {
    if (!deleting) return;
    setBusyDelete(true);
    try {
      await employeesApi.delete(deleting.id);
      toast.push('Працівника видалено', 'success');
      setDeleting(null);
      await load();
    } catch (err) {
      toast.push(errorMessage(err), 'error');
    } finally {
      setBusyDelete(false);
    }
  };

  return (
    <div>
      <PageHeader title="Працівники" desc={`Знайдено: ${employees.length}`}>
        <button className="btn btn-success" onClick={openCreate}>+ Додати працівника</button>
      </PageHeader>

      <div className="filters-card">
        <div className="filter-item search">
          <label>Пошук</label>
          <input type="text" placeholder="ПІБ або посада…" value={search} onChange={(e) => setSearch(e.target.value)} />
        </div>
        <div className="filter-item">
          <label>Підрозділ</label>
          <select value={filterDept} onChange={(e) => setFilterDept(e.target.value)}>
            <option value="">Всі</option>
            {departments.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
          </select>
        </div>
      </div>

      <div className="card">
        {loading ? (
          <Spinner />
        ) : employees.length === 0 ? (
          <EmptyState title="Працівників не знайдено" />
        ) : (
          <div className="table-container">
            <table>
              <thead>
                <tr><th>ПІБ</th><th>Посада</th><th>Підрозділ</th><th>Телефон</th><th>Email</th><th>Статус</th><th>Дії</th></tr>
              </thead>
              <tbody>
                {employees.map((e) => (
                  <tr key={e.id}>
                    <td>{e.full_name}</td>
                    <td>{e.position}</td>
                    <td>{deptName(e.department_id)}</td>
                    <td>{e.phone || '—'}</td>
                    <td>{e.email || '—'}</td>
                    <td>
                      <span className={`badge ${e.employment_status === 'ACTIVE' ? 'badge-green' : 'badge-gray'}`}>
                        {e.employment_status === 'ACTIVE' ? 'Працює' : 'Звільнено'}
                      </span>
                    </td>
                    <td>
                      <button className="btn btn-ghost btn-sm" onClick={() => openEdit(e)}>Редагувати</button>
                      <button className="btn btn-ghost btn-sm" style={{ color: 'var(--danger)' }} onClick={() => setDeleting(e)}>Видалити</button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {modalOpen && (
        <Modal title={editing ? 'Редагувати працівника' : 'Додати працівника'} onClose={() => setModalOpen(false)}>
          <form onSubmit={handleSave}>
            <Field label="ПІБ">
              <input value={form.full_name} onChange={(e) => set({ full_name: e.target.value })} required />
            </Field>
            <div className="form-row">
              <Field label="Посада">
                <input value={form.position} onChange={(e) => set({ position: e.target.value })} required />
              </Field>
              <Field label="Підрозділ">
                <select value={form.department_id} onChange={(e) => set({ department_id: e.target.value })} required>
                  <option value="">Оберіть…</option>
                  {departments.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
                </select>
              </Field>
            </div>
            <div className="form-row">
              <Field label="Телефон">
                <input value={form.phone} onChange={(e) => set({ phone: e.target.value })} placeholder="+380…" />
              </Field>
              <Field label="Email">
                <input type="email" value={form.email} onChange={(e) => set({ email: e.target.value })} />
              </Field>
            </div>
            <Field label="Статус">
              <select value={form.employment_status} onChange={(e) => set({ employment_status: e.target.value })}>
                <option value="ACTIVE">Працює</option>
                <option value="DISMISSED">Звільнено</option>
              </select>
            </Field>
            <div className="modal-actions">
              <button type="button" className="btn btn-secondary" onClick={() => setModalOpen(false)}>Скасувати</button>
              <button type="submit" className="btn btn-success" disabled={saving}>{saving ? 'Збереження…' : 'Зберегти'}</button>
            </div>
          </form>
        </Modal>
      )}

      {deleting && (
        <ConfirmDialog
          title="Видалити працівника"
          message={`Видалити «${deleting.full_name}»? Дію не можна скасувати.`}
          busy={busyDelete}
          onConfirm={handleDelete}
          onCancel={() => setDeleting(null)}
        />
      )}
    </div>
  );
}
