import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { disposalsApi, assetsApi, employeesApi } from '../services/api';
import type { Disposal, Asset, Employee } from '../types';
import { useToast } from '../components/Toast';
import { Spinner, EmptyState, Modal, Field, PageHeader } from '../components/ui';
import { formatMoney, errorMessage, todayISO } from '../utils/format';

export default function DisposalsPage() {
  const toast = useToast();
  const [disposals, setDisposals] = useState<Disposal[]>([]);
  const [assets, setAssets] = useState<Asset[]>([]);
  const [employees, setEmployees] = useState<Employee[]>([]);
  const [loading, setLoading] = useState(true);

  const [modalOpen, setModalOpen] = useState(false);
  const [assetId, setAssetId] = useState('');
  const [disposalDate, setDisposalDate] = useState(todayISO());
  const [reason, setReason] = useState('');
  const [notes, setNotes] = useState('');
  const [responsibleId, setResponsibleId] = useState('');
  const [saving, setSaving] = useState(false);

  const load = () => disposalsApi.getAll().then((res) => setDisposals(res.data));

  useEffect(() => {
    setLoading(true);
    Promise.all([
      load(),
      assetsApi.getAll().then((res) => setAssets(res.data)),
      employeesApi.getAll().then((res) => setEmployees(res.data)),
    ]).finally(() => setLoading(false));
  }, []);

  const assetOf = (id: string) => assets.find((a) => a.id === id);
  const totalWritten = disposals.reduce((sum, d) => sum + (d.asset_value_at_disposal || 0), 0);

  const openCreate = () => {
    setAssetId('');
    setDisposalDate(todayISO());
    setReason('');
    setNotes('');
    setResponsibleId('');
    setModalOpen(true);
  };

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    const asset = assetOf(assetId);
    setSaving(true);
    try {
      await disposalsApi.create({
        asset_id: assetId,
        disposal_date: disposalDate,
        reason,
        responsible_employee_id: responsibleId || null,
        asset_value_at_disposal: asset?.current_value ?? asset?.purchase_cost ?? 0,
        notes,
      });
      toast.push('Майно списано, статус оновлено', 'success');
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
      <PageHeader title="Списання майна" desc={`Актів: ${disposals.length} · на суму ${formatMoney(totalWritten)}`}>
        <button className="btn btn-success" onClick={openCreate}>+ Списати майно</button>
      </PageHeader>

      <div className="card">
        {loading ? (
          <Spinner />
        ) : disposals.length === 0 ? (
          <EmptyState title="Списань ще немає" hint="Списане майно автоматично отримує статус «Списано»" />
        ) : (
          <div className="table-container">
            <table>
              <thead>
                <tr><th>Дата</th><th>Майно</th><th className="wrap">Причина</th><th className="num">Вартість</th><th className="wrap">Примітки</th></tr>
              </thead>
              <tbody>
                {disposals.map((d) => {
                  const a = assetOf(d.asset_id);
                  return (
                    <tr key={d.id}>
                      <td>{d.disposal_date}</td>
                      <td>{a ? <Link className="link" to={`/assets/${a.id}`}>{a.name}</Link> : '—'}</td>
                      <td className="wrap">{d.reason}</td>
                      <td className="num">{formatMoney(d.asset_value_at_disposal)}</td>
                      <td className="wrap">{d.notes || '—'}</td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>

      {modalOpen && (
        <Modal title="Списати майно" onClose={() => setModalOpen(false)}>
          <form onSubmit={handleSave}>
            <Field label="Майно">
              <select value={assetId} onChange={(e) => setAssetId(e.target.value)} required>
                <option value="">Оберіть…</option>
                {assets.filter((a) => a.status === 'ACTIVE').map((a) => (
                  <option key={a.id} value={a.id}>{a.name} ({a.inventory_number}) — {formatMoney(a.purchase_cost)}</option>
                ))}
              </select>
            </Field>
            <div className="form-row">
              <Field label="Дата списання">
                <input type="date" value={disposalDate} onChange={(e) => setDisposalDate(e.target.value)} required />
              </Field>
              <Field label="Відповідальна особа">
                <select value={responsibleId} onChange={(e) => setResponsibleId(e.target.value)}>
                  <option value="">Не вказано</option>
                  {employees.map((emp) => <option key={emp.id} value={emp.id}>{emp.full_name}</option>)}
                </select>
              </Field>
            </div>
            <Field label="Причина">
              <textarea value={reason} onChange={(e) => setReason(e.target.value)} required placeholder="Наприклад: фізичний знос, непридатність до ремонту" />
            </Field>
            <Field label="Примітки">
              <textarea value={notes} onChange={(e) => setNotes(e.target.value)} />
            </Field>
            <div className="modal-actions">
              <button type="button" className="btn btn-secondary" onClick={() => setModalOpen(false)}>Скасувати</button>
              <button type="submit" className="btn btn-danger" disabled={saving}>{saving ? 'Збереження…' : 'Списати'}</button>
            </div>
          </form>
        </Modal>
      )}
    </div>
  );
}
