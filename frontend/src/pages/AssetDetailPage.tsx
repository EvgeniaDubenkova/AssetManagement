import { useEffect, useState } from 'react';
import { useParams, useNavigate, Link } from 'react-router-dom';
import { assetsApi, categoriesApi, departmentsApi, employeesApi, movementsApi, depreciationApi } from '../services/api';
import type { Asset, AssetDepreciation, Category, Department, Employee, Movement } from '../types';
import { useToast } from '../components/Toast';
import { StatusBadge, ConditionBadge, Spinner, EmptyState, ConfirmDialog } from '../components/ui';
import { formatMoney, wearColor, errorMessage } from '../utils/format';

export default function AssetDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const toast = useToast();
  const [asset, setAsset] = useState<Asset | null>(null);
  const [dep, setDep] = useState<AssetDepreciation | null>(null);
  const [categories, setCategories] = useState<Category[]>([]);
  const [departments, setDepartments] = useState<Department[]>([]);
  const [employees, setEmployees] = useState<Employee[]>([]);
  const [movements, setMovements] = useState<Movement[]>([]);
  const [loading, setLoading] = useState(true);
  const [confirmDelete, setConfirmDelete] = useState(false);
  const [busyDelete, setBusyDelete] = useState(false);

  useEffect(() => {
    if (!id) return;
    setLoading(true);
    Promise.all([
      assetsApi.getById(id).then((res) => setAsset(res.data)),
      categoriesApi.getAll().then((res) => setCategories(res.data)),
      departmentsApi.getAll().then((res) => setDepartments(res.data)),
      employeesApi.getAll().then((res) => setEmployees(res.data)),
      movementsApi.getAll({ asset_id: id }).then((res) => setMovements(res.data)),
      depreciationApi.getByAsset(id).then((res) => setDep(res.data)).catch(() => setDep(null)),
    ]).finally(() => setLoading(false));
  }, [id]);

  const handleDelete = async () => {
    if (!asset) return;
    setBusyDelete(true);
    try {
      await assetsApi.delete(asset.id);
      toast.push('Майно видалено', 'success');
      navigate('/assets');
    } catch (err) {
      toast.push(errorMessage(err), 'error');
    } finally {
      setBusyDelete(false);
    }
  };

  if (loading) return <Spinner />;
  if (!asset) return <EmptyState title="Майно не знайдено" />;

  const catName = categories.find((c) => c.id === asset.category_id)?.name || '—';
  const deptName = departments.find((d) => d.id === asset.department_id)?.name || 'Не призначено';
  const empName = employees.find((e) => e.id === asset.responsible_employee_id)?.full_name || 'Не призначено';

  return (
    <div>
      <button className="back-link" onClick={() => navigate('/assets')}>← До списку майна</button>
      <div className="page-header">
        <div>
          <h1>{asset.name}</h1>
          <p className="desc">Інвентарний номер: {asset.inventory_number}</p>
        </div>
        <div className="actions">
          <Link className="btn btn-secondary" to="/assets">Редагувати у списку</Link>
          <button className="btn btn-danger" onClick={() => setConfirmDelete(true)}>Видалити</button>
        </div>
      </div>

      <div className="card-grid-2">
        <div className="card">
          <h2 className="card-title">Основна інформація</h2>
          <div className="detail-grid">
            <div className="detail-item"><span className="detail-label">Назва</span><span className="detail-value">{asset.name}</span></div>
            <div className="detail-item"><span className="detail-label">Категорія</span><span className="detail-value">{catName}</span></div>
            <div className="detail-item"><span className="detail-label">Опис</span><span className="detail-value">{asset.description || '—'}</span></div>
            <div className="detail-item"><span className="detail-label">Місцезнаходження</span><span className="detail-value">{asset.location || '—'}</span></div>
            <div className="detail-item"><span className="detail-label">Підрозділ</span><span className="detail-value">{deptName}</span></div>
            <div className="detail-item"><span className="detail-label">Відповідальна особа</span><span className="detail-value">{empName}</span></div>
            <div className="detail-item"><span className="detail-label">Стан</span><span className="detail-value"><ConditionBadge value={asset.condition} /></span></div>
            <div className="detail-item"><span className="detail-label">Статус</span><span className="detail-value"><StatusBadge value={asset.status} /></span></div>
          </div>
        </div>

        <div className="card">
          <h2 className="card-title">Вартість та знос</h2>
          <div className="detail-grid">
            <div className="detail-item"><span className="detail-label">Дата закупівлі</span><span className="detail-value">{asset.purchase_date}</span></div>
            <div className="detail-item"><span className="detail-label">Вартість закупівлі</span><span className="detail-value">{formatMoney(asset.purchase_cost)}</span></div>
            <div className="detail-item"><span className="detail-label">Поточна вартість</span><span className="detail-value">{formatMoney(asset.current_value)}</span></div>
            {dep && (
              <>
                <div className="detail-item"><span className="detail-label">Норма зносу</span><span className="detail-value">{dep.annual_rate}% / рік</span></div>
                <div className="detail-item"><span className="detail-label">Років у використанні</span><span className="detail-value">{dep.years_in_use}</span></div>
                <div className="detail-item"><span className="detail-label">Нарахований знос</span><span className="detail-value">{formatMoney(dep.depreciated_amount)}</span></div>
                <div className="detail-item"><span className="detail-label">Залишкова вартість</span><span className="detail-value">{formatMoney(dep.residual_value)}</span></div>
                <div className="detail-item">
                  <span className="detail-label">Рівень зносу</span>
                  <span className="detail-value" style={{ color: wearColor(dep.depreciation_percent), fontWeight: 700 }}>
                    {dep.depreciation_percent}%
                  </span>
                </div>
              </>
            )}
          </div>
        </div>
      </div>

      <div className="card">
        <h2 className="card-title">Історія переміщень</h2>
        {movements.length === 0 ? (
          <EmptyState title="Переміщень не зареєстровано" />
        ) : (
          <div className="table-container">
            <table>
              <thead>
                <tr><th>Дата</th><th>Звідки</th><th>Куди</th><th className="wrap">Причина</th></tr>
              </thead>
              <tbody>
                {movements.map((m) => (
                  <tr key={m.id}>
                    <td>{m.movement_date}</td>
                    <td>{m.from_location}</td>
                    <td>{m.to_location}</td>
                    <td className="wrap">{m.reason || '—'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {confirmDelete && (
        <ConfirmDialog
          title="Видалити майно"
          message={`Видалити «${asset.name}» (${asset.inventory_number})? Дію не можна скасувати.`}
          busy={busyDelete}
          onConfirm={handleDelete}
          onCancel={() => setConfirmDelete(false)}
        />
      )}
    </div>
  );
}
