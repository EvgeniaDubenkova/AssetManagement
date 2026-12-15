import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { assetsApi, categoriesApi, departmentsApi, employeesApi, depreciationApi } from '../services/api';
import type { Asset, AssetDepreciation, Category, Department, Employee } from '../types';
import { useToast } from '../components/Toast';
import { StatusBadge, ConditionBadge, Spinner, EmptyState, Modal, ConfirmDialog, Field, PageHeader } from '../components/ui';
import { formatMoney, wearColor, errorMessage } from '../utils/format';
import { conditionMeta, statusMeta } from '../components/ui';

interface AssetForm {
  inventory_number: string;
  name: string;
  description: string;
  category_id: string;
  purchase_date: string;
  purchase_cost: string;
  current_value: string;
  condition: string;
  location: string;
  responsible_employee_id: string;
  department_id: string;
  status: string;
}

const emptyForm: AssetForm = {
  inventory_number: '',
  name: '',
  description: '',
  category_id: '',
  purchase_date: '',
  purchase_cost: '',
  current_value: '',
  condition: 'GOOD',
  location: '',
  responsible_employee_id: '',
  department_id: '',
  status: 'ACTIVE',
};

function toForm(a: Asset): AssetForm {
  return {
    inventory_number: a.inventory_number,
    name: a.name,
    description: a.description || '',
    category_id: a.category_id,
    purchase_date: a.purchase_date,
    purchase_cost: String(a.purchase_cost),
    current_value: a.current_value !== null && a.current_value !== undefined ? String(a.current_value) : '',
    condition: a.condition,
    location: a.location || '',
    responsible_employee_id: a.responsible_employee_id || '',
    department_id: a.department_id || '',
    status: a.status,
  };
}

export default function AssetsPage() {
  const toast = useToast();
  const [assets, setAssets] = useState<Asset[]>([]);
  const [categories, setCategories] = useState<Category[]>([]);
  const [departments, setDepartments] = useState<Department[]>([]);
  const [employees, setEmployees] = useState<Employee[]>([]);
  const [depMap, setDepMap] = useState<Record<string, AssetDepreciation>>({});
  const [loading, setLoading] = useState(true);

  const [search, setSearch] = useState('');
  const [filterCategory, setFilterCategory] = useState('');
  const [filterDepartment, setFilterDepartment] = useState('');
  const [filterStatus, setFilterStatus] = useState('');
  const [filterCondition, setFilterCondition] = useState('');
  const [sortBy, setSortBy] = useState('');
  const [sortOrder, setSortOrder] = useState('asc');

  const [modalOpen, setModalOpen] = useState(false);
  const [editing, setEditing] = useState<Asset | null>(null);
  const [form, setForm] = useState<AssetForm>(emptyForm);
  const [saving, setSaving] = useState(false);
  const [deleting, setDeleting] = useState<Asset | null>(null);
  const [busyDelete, setBusyDelete] = useState(false);

  const loadAssets = () => {
    const params: Record<string, string> = {};
    if (search) params.search = search;
    if (filterCategory) params.category_id = filterCategory;
    if (filterDepartment) params.department_id = filterDepartment;
    if (filterStatus) params.status = filterStatus;
    if (filterCondition) params.condition = filterCondition;
    if (sortBy) {
      params.sort_by = sortBy;
      params.sort_order = sortOrder;
    }
    return assetsApi.getAll(params).then((res) => setAssets(res.data));
  };

  const loadDep = () => {
    return depreciationApi.getOverview().then((res) => {
      const map: Record<string, AssetDepreciation> = {};
      res.data.forEach((d: AssetDepreciation) => { map[d.id] = d; });
      setDepMap(map);
    });
  };

  useEffect(() => {
    setLoading(true);
    Promise.all([
      loadAssets(),
      loadDep(),
      categoriesApi.getAll().then((res) => setCategories(res.data)),
      departmentsApi.getAll().then((res) => setDepartments(res.data)),
      employeesApi.getAll().then((res) => setEmployees(res.data)),
    ]).finally(() => setLoading(false));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [search, filterCategory, filterDepartment, filterStatus, filterCondition, sortBy, sortOrder]);

  const refresh = () => Promise.all([loadAssets(), loadDep()]);

  const openCreate = () => {
    setEditing(null);
    setForm(emptyForm);
    setModalOpen(true);
  };

  const openEdit = (a: Asset) => {
    setEditing(a);
    setForm(toForm(a));
    setModalOpen(true);
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    setSaving(true);
    const payload = {
      ...form,
      purchase_cost: parseFloat(form.purchase_cost),
      current_value: form.current_value ? parseFloat(form.current_value) : null,
      responsible_employee_id: form.responsible_employee_id || null,
      department_id: form.department_id || null,
    };
    try {
      if (editing) {
        await assetsApi.update(editing.id, payload);
        toast.push('Майно оновлено', 'success');
      } else {
        await assetsApi.create(payload);
        toast.push('Майно створено', 'success');
      }
      setModalOpen(false);
      await refresh();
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
      await assetsApi.delete(deleting.id);
      toast.push('Майно видалено', 'success');
      setDeleting(null);
      await refresh();
    } catch (err) {
      toast.push(errorMessage(err), 'error');
    } finally {
      setBusyDelete(false);
    }
  };

  const resetFilters = () => {
    setSearch('');
    setFilterCategory('');
    setFilterDepartment('');
    setFilterStatus('');
    setFilterCondition('');
    setSortBy('');
    setSortOrder('asc');
  };

  const set = (patch: Partial<AssetForm>) => setForm((f) => ({ ...f, ...patch }));

  return (
    <div>
      <PageHeader title="Майно підприємства" desc={`Знайдено: ${assets.length}`}>
        <button className="btn btn-success" onClick={openCreate}>+ Додати майно</button>
      </PageHeader>

      <div className="filters-card">
        <div className="filter-item search">
          <label>Пошук</label>
          <input type="text" placeholder="Назва, інв. номер, опис, місце…" value={search} onChange={(e) => setSearch(e.target.value)} />
        </div>
        <div className="filter-item">
          <label>Категорія</label>
          <select value={filterCategory} onChange={(e) => setFilterCategory(e.target.value)}>
            <option value="">Всі</option>
            {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
          </select>
        </div>
        <div className="filter-item">
          <label>Підрозділ</label>
          <select value={filterDepartment} onChange={(e) => setFilterDepartment(e.target.value)}>
            <option value="">Всі</option>
            {departments.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
          </select>
        </div>
        <div className="filter-item">
          <label>Статус</label>
          <select value={filterStatus} onChange={(e) => setFilterStatus(e.target.value)}>
            <option value="">Всі</option>
            {Object.entries(statusMeta).map(([k, v]) => <option key={k} value={k}>{v.label}</option>)}
          </select>
        </div>
        <div className="filter-item">
          <label>Стан</label>
          <select value={filterCondition} onChange={(e) => setFilterCondition(e.target.value)}>
            <option value="">Всі</option>
            {Object.entries(conditionMeta).map(([k, v]) => <option key={k} value={k}>{v.label}</option>)}
          </select>
        </div>
        <div className="filter-item">
          <label>Сортування</label>
          <select value={sortBy} onChange={(e) => setSortBy(e.target.value)}>
            <option value="">Без сортування</option>
            <option value="name">Назва</option>
            <option value="purchase_cost">Вартість</option>
            <option value="purchase_date">Дата закупівлі</option>
            <option value="inventory_number">Інв. номер</option>
          </select>
        </div>
        <div className="filter-item">
          <label>Порядок</label>
          <select value={sortOrder} onChange={(e) => setSortOrder(e.target.value)}>
            <option value="asc">За зростанням</option>
            <option value="desc">За спаданням</option>
          </select>
        </div>
        <button className="btn btn-secondary btn-sm" onClick={resetFilters}>Скинути</button>
      </div>

      <div className="card">
        {loading ? (
          <Spinner />
        ) : assets.length === 0 ? (
          <EmptyState title="Майно не знайдено" hint="Змініть фільтри або додайте першу одиницю майна" />
        ) : (
          <>
            <div className="table-toolbar"><span>Знайдено: {assets.length}</span></div>
            <div className="table-container">
              <table>
                <thead>
                  <tr>
                    <th>Інв. номер</th>
                    <th>Назва</th>
                    <th>Категорія</th>
                    <th>Підрозділ</th>
                    <th className="num">Вартість</th>
                    <th className="num">Залишкова</th>
                    <th className="num">Знос</th>
                    <th>Стан</th>
                    <th>Статус</th>
                    <th>Дії</th>
                  </tr>
                </thead>
                <tbody>
                  {assets.map((a) => {
                    const dep = depMap[a.id];
                    return (
                      <tr key={a.id}>
                        <td>{a.inventory_number}</td>
                        <td><Link className="link" to={`/assets/${a.id}`}>{a.name}</Link></td>
                        <td>{categories.find((c) => c.id === a.category_id)?.name || '—'}</td>
                        <td>{departments.find((d) => d.id === a.department_id)?.name || '—'}</td>
                        <td className="num">{formatMoney(a.purchase_cost)}</td>
                        <td className="num">{dep ? formatMoney(dep.residual_value) : '—'}</td>
                        <td className="num" style={{ color: dep ? wearColor(dep.depreciation_percent) : undefined, fontWeight: 600 }}>
                          {dep ? `${dep.depreciation_percent}%` : '—'}
                        </td>
                        <td><ConditionBadge value={a.condition} /></td>
                        <td><StatusBadge value={a.status} /></td>
                        <td>
                          <button className="btn btn-ghost btn-sm" onClick={() => openEdit(a)}>Редагувати</button>
                          <button className="btn btn-ghost btn-sm" style={{ color: 'var(--danger)' }} onClick={() => setDeleting(a)}>Видалити</button>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </>
        )}
      </div>

      {modalOpen && (
        <Modal title={editing ? 'Редагувати майно' : 'Додати майно'} onClose={() => setModalOpen(false)} wide>
          <form onSubmit={handleSave}>
            <div className="form-row">
              <Field label="Інвентарний номер">
                <input value={form.inventory_number} onChange={(e) => set({ inventory_number: e.target.value })} required disabled={!!editing} />
              </Field>
              <Field label="Назва">
                <input value={form.name} onChange={(e) => set({ name: e.target.value })} required />
              </Field>
            </div>
            <Field label="Опис">
              <textarea value={form.description} onChange={(e) => set({ description: e.target.value })} />
            </Field>
            <div className="form-row">
              <Field label="Категорія">
                <select value={form.category_id} onChange={(e) => set({ category_id: e.target.value })} required>
                  <option value="">Оберіть…</option>
                  {categories.map((c) => <option key={c.id} value={c.id}>{c.name}</option>)}
                </select>
              </Field>
              <Field label="Підрозділ">
                <select value={form.department_id} onChange={(e) => set({ department_id: e.target.value })}>
                  <option value="">Не призначено</option>
                  {departments.map((d) => <option key={d.id} value={d.id}>{d.name}</option>)}
                </select>
              </Field>
            </div>
            <div className="form-row">
              <Field label="Дата закупівлі">
                <input type="date" value={form.purchase_date} onChange={(e) => set({ purchase_date: e.target.value })} required />
              </Field>
              <Field label="Місцезнаходження">
                <input value={form.location} onChange={(e) => set({ location: e.target.value })} placeholder="Кабінет 101" />
              </Field>
            </div>
            <div className="form-row">
              <Field label="Вартість закупівлі (₴)">
                <input type="number" step="0.01" min="0" value={form.purchase_cost} onChange={(e) => set({ purchase_cost: e.target.value })} required />
              </Field>
              <Field label="Поточна вартість (₴)">
                <input type="number" step="0.01" min="0" value={form.current_value} onChange={(e) => set({ current_value: e.target.value })} />
              </Field>
            </div>
            <div className="form-row">
              <Field label="Стан">
                <select value={form.condition} onChange={(e) => set({ condition: e.target.value })}>
                  {Object.entries(conditionMeta).map(([k, v]) => <option key={k} value={k}>{v.label}</option>)}
                </select>
              </Field>
              <Field label="Статус">
                <select value={form.status} onChange={(e) => set({ status: e.target.value })}>
                  {Object.entries(statusMeta).map(([k, v]) => <option key={k} value={k}>{v.label}</option>)}
                </select>
              </Field>
            </div>
            <Field label="Відповідальна особа">
              <select value={form.responsible_employee_id} onChange={(e) => set({ responsible_employee_id: e.target.value })}>
                <option value="">Не призначено</option>
                {employees.map((emp) => <option key={emp.id} value={emp.id}>{emp.full_name} — {emp.position}</option>)}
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
          title="Видалити майно"
          message={`Видалити «${deleting.name}» (${deleting.inventory_number})? Дію не можна скасувати.`}
          busy={busyDelete}
          onConfirm={handleDelete}
          onCancel={() => setDeleting(null)}
        />
      )}
    </div>
  );
}
