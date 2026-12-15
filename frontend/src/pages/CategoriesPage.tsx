import { useEffect, useState } from 'react';
import { categoriesApi, assetsApi } from '../services/api';
import type { Category, Asset } from '../types';
import { useToast } from '../components/Toast';
import { Spinner, EmptyState, Modal, ConfirmDialog, Field, PageHeader } from '../components/ui';
import { errorMessage } from '../utils/format';

export default function CategoriesPage() {
  const toast = useToast();
  const [categories, setCategories] = useState<Category[]>([]);
  const [assets, setAssets] = useState<Asset[]>([]);
  const [loading, setLoading] = useState(true);

  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState<Category | null>(null);
  const [name, setName] = useState('');
  const [description, setDescription] = useState('');
  const [rate, setRate] = useState('10');
  const [saving, setSaving] = useState(false);
  const [deleting, setDeleting] = useState<Category | null>(null);
  const [busyDelete, setBusyDelete] = useState(false);

  const load = () => categoriesApi.getAll().then((res) => setCategories(res.data));

  useEffect(() => {
    setLoading(true);
    Promise.all([
      load(),
      assetsApi.getAll().then((res) => setAssets(res.data)),
    ]).finally(() => setLoading(false));
  }, []);

  const assetCount = (catId: string) => assets.filter((a) => a.category_id === catId).length;

  const openCreate = () => {
    setEditing(null);
    setName('');
    setDescription('');
    setRate('10');
    setModalOpen(true);
  };

  const openEdit = (c: Category) => {
    setEditing(c);
    setName(c.name);
    setDescription(c.description || '');
    setRate(String(c.depreciation_rate));
    setModalOpen(true);
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    const payload = { name, description, depreciation_rate: parseFloat(rate) || 10 };
    try {
      if (editing) {
        await categoriesApi.update(editing.id, payload);
        toast.push('Категорію оновлено', 'success');
      } else {
        await categoriesApi.create(payload);
        toast.push('Категорію створено', 'success');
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
      await categoriesApi.delete(deleting.id);
      toast.push('Категорію видалено', 'success');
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
      <PageHeader title="Категорії майна" desc={`Всього: ${categories.length}`}>
        <button className="btn btn-success" onClick={openCreate}>+ Додати категорію</button>
      </PageHeader>

      <div className="card">
        {loading ? (
          <Spinner />
        ) : categories.length === 0 ? (
          <EmptyState title="Категорій немає" />
        ) : (
          <div className="table-container">
            <table>
              <thead>
                <tr><th>Назва</th><th className="wrap">Опис</th><th className="num">Норма зносу</th><th className="num">Активів</th><th>Дії</th></tr>
              </thead>
              <tbody>
                {categories.map((c) => (
                  <tr key={c.id}>
                    <td><b>{c.name}</b></td>
                    <td className="wrap">{c.description || '—'}</td>
                    <td className="num">{c.depreciation_rate}% / рік</td>
                    <td className="num">{assetCount(c.id)}</td>
                    <td>
                      <button className="btn btn-ghost btn-sm" onClick={() => openEdit(c)}>Редагувати</button>
                      <button className="btn btn-ghost btn-sm" style={{ color: 'var(--danger)' }} onClick={() => setDeleting(c)}>Видалити</button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {modalOpen && (
        <Modal title={editing ? 'Редагувати категорію' : 'Додати категорію'} onClose={() => setModalOpen(false)}>
          <form onSubmit={handleSave}>
            <Field label="Назва">
              <input value={name} onChange={(e) => setName(e.target.value)} required />
            </Field>
            <Field label="Опис">
              <textarea value={description} onChange={(e) => setDescription(e.target.value)} />
            </Field>
            <Field label="Норма зносу (% на рік)">
              <input type="number" step="0.1" min="0" max="100" value={rate} onChange={(e) => setRate(e.target.value)} />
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
          title="Видалити категорію"
          message={`Видалити «${deleting.name}»? Дію не можна скасувати.`}
          busy={busyDelete}
          onConfirm={handleDelete}
          onCancel={() => setDeleting(null)}
        />
      )}
    </div>
  );
}
