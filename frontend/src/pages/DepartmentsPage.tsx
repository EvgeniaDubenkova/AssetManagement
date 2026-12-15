import { useEffect, useState } from 'react';
import { departmentsApi, employeesApi } from '../services/api';
import type { Department, Employee } from '../types';
import { useToast } from '../components/Toast';
import { Spinner, EmptyState, Modal, ConfirmDialog, Field, PageHeader } from '../components/ui';
import { errorMessage } from '../utils/format';

export default function DepartmentsPage() {
  const toast = useToast();
  const [departments, setDepartments] = useState<Department[]>([]);
  const [employees, setEmployees] = useState<Employee[]>([]);
  const [loading, setLoading] = useState(true);

  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState<Department | null>(null);
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [saving, setSaving] = useState(false);
  const [deleting, setDeleting] = useState<Department | null>(null);
  const [busyDelete, setBusyDelete] = useState(false);

  const load = () => departmentsApi.getAll().then((res) => setDepartments(res.data));

  useEffect(() => {
    setLoading(true);
    Promise.all([
      load(),
      employeesApi.getAll().then((res) => setEmployees(res.data)),
    ]).finally(() => setLoading(false));
  }, []);

  const headCount = (deptId: string) => employees.filter((e) => e.department_id === deptId).length;

  const openCreate = () => {
    setEditing(null);
    setName('');
    setDescription('');
    setModalOpen(true);
  };

  const openEdit = (d: Department) => {
    setEditing(d);
    setName(d.name);
    setDescription(d.description || '');
    setModalOpen(true);
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    try {
      if (editing) {
        await departmentsApi.update(editing.id, { name, description });
        toast.push('Підрозділ оновлено', 'success');
      } else {
        await departmentsApi.create({ name, description });
        toast.push('Підрозділ створено', 'success');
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
      await departmentsApi.delete(deleting.id);
      toast.push('Підрозділ видалено', 'success');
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
      <PageHeader title="Підрозділи" desc={`Всього: ${departments.length}`}>
        <button className="btn btn-success" onClick={openCreate}>+ Додати підрозділ</button>
      </PageHeader>

      <div className="card">
        {loading ? (
          <Spinner />
        ) : departments.length === 0 ? (
          <EmptyState title="Підрозділів немає" />
        ) : (
          <div className="table-container">
            <table>
              <thead>
                <tr><th>Назва</th><th className="wrap">Опис</th><th className="num">Працівників</th><th>Дії</th></tr>
              </thead>
              <tbody>
                {departments.map((d) => (
                  <tr key={d.id}>
                    <td><b>{d.name}</b></td>
                    <td className="wrap">{d.description || '—'}</td>
                    <td className="num">{headCount(d.id)}</td>
                    <td>
                      <button className="btn btn-ghost btn-sm" onClick={() => openEdit(d)}>Редагувати</button>
                      <button className="btn btn-ghost btn-sm" style={{ color: 'var(--danger)' }} onClick={() => setDeleting(d)}>Видалити</button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {modalOpen && (
        <Modal title={editing ? 'Редагувати підрозділ' : 'Додати підрозділ'} onClose={() => setModalOpen(false)}>
          <form onSubmit={handleSave}>
            <Field label="Назва">
              <input value={name} onChange={(e) => setName(e.target.value)} required />
            </Field>
            <Field label="Опис">
              <textarea value={description} onChange={(e) => setDescription(e.target.value)} />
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
          title="Видалити підрозділ"
          message={`Видалити «${deleting.name}»? Дію не можна скасувати.`}
          busy={busyDelete}
          onConfirm={handleDelete}
          onCancel={() => setDeleting(null)}
        />
      )}
    </div>
  );
}
