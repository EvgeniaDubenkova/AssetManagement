import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { statisticsApi, movementsApi, depreciationApi } from '../services/api';
import type { Statistics, Movement, AssetDepreciation } from '../types';
import { Spinner, EmptyState, PageHeader } from '../components/ui';
import { formatMoney, wearColor } from '../utils/format';

function BarChart({ data, format }: { data: Record<string, number>; format?: (v: number) => string }) {
  const entries = Object.entries(data);
  if (entries.length === 0) return <EmptyState title="Немає даних" />;
  const max = Math.max(...entries.map(([, v]) => v), 1);
  const fmt = format || ((v: number) => String(v));
  return (
    <div>
      {entries.map(([label, value]) => (
        <div className="chart-bar" key={label}>
          <span className="label" title={label}>{label}</span>
          <div className="bar">
            <div className="bar-fill" style={{ width: `${Math.max((value / max) * 100, 4)}%` }}>
              {fmt(value)}
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}

export default function DashboardPage() {
  const [stats, setStats] = useState<Statistics | null>(null);
  const [recentMovements, setRecentMovements] = useState<Movement[]>([]);
  const [worn, setWorn] = useState<AssetDepreciation[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    Promise.all([
      statisticsApi.get(),
      movementsApi.getAll(),
      depreciationApi.getOverview(),
    ])
      .then(([s, m, d]) => {
        setStats(s.data);
        setRecentMovements(m.data.slice(0, 5));
        setWorn([...d.data].sort((a, b) => b.depreciation_percent - a.depreciation_percent).slice(0, 5));
      })
      .finally(() => setLoading(false));
  }, []);

  if (loading) return <Spinner />;
  if (!stats) return <EmptyState title="Не вдалося завантажити статистику" />;

  const wearByDept: Record<string, number> = {};
  Object.entries(stats.depreciation_by_department || {}).forEach(([dept, vals]) => {
    wearByDept[dept] = vals.depreciated_amount;
  });

  return (
    <div>
      <PageHeader title="Панель керування" desc="Ключові показники стану майна підприємства" />

      <div className="stats-grid">
        <div className="stat-card">
          <h3>Всього майна</h3>
          <div className="value">{stats.total_assets}</div>
          <div className="hint">одиниць на обліку</div>
        </div>
        <div className="stat-card green">
          <h3>Загальна вартість</h3>
          <div className="value">{formatMoney(stats.total_value)}</div>
          <div className="hint">початкова вартість</div>
        </div>
        <div className="stat-card cyan">
          <h3>Залишкова вартість</h3>
          <div className="value">{formatMoney(stats.total_residual_value || 0)}</div>
          <div className="hint">з урахуванням зносу</div>
        </div>
        <div className="stat-card green">
          <h3>Активне</h3>
          <div className="value">{stats.active_assets}</div>
          <div className="hint">в експлуатації</div>
        </div>
        <div className="stat-card orange">
          <h3>На ремонті</h3>
          <div className="value">{stats.in_repair_assets}</div>
          <div className="hint">потребує уваги</div>
        </div>
        <div className="stat-card red">
          <h3>Списано</h3>
          <div className="value">{stats.written_off_assets}</div>
          <div className="hint">виведено з обліку</div>
        </div>
      </div>

      <div className="card-grid-2">
        <div className="card">
          <h2 className="card-title">Майно за категоріями</h2>
          <BarChart data={stats.assets_by_category} />
        </div>
        <div className="card">
          <h2 className="card-title">Майно за підрозділами</h2>
          <BarChart data={stats.assets_by_department} />
        </div>
      </div>

      <div className="card-grid-2">
        <div className="card">
          <h2 className="card-title">Знос майна по підрозділах, ₴</h2>
          <BarChart data={wearByDept} format={(v) => v.toLocaleString('uk-UA')} />
        </div>
        <div className="card">
          <h2 className="card-title">Стан майна</h2>
          <BarChart data={stats.assets_by_condition} />
        </div>
      </div>

      <div className="card-grid-2">
        <div className="card">
          <h2 className="card-title">Найбільш зношене майно</h2>
          {worn.length === 0 ? (
            <EmptyState title="Немає даних про знос" />
          ) : (
            worn.map((a) => (
              <div className="wear-list-item" key={a.id}>
                <Link className="link" to={`/assets/${a.id}`}>{a.name}</Link>
                <span className="wear-percent" style={{ color: wearColor(a.depreciation_percent) }}>
                  {a.depreciation_percent}%
                </span>
              </div>
            ))
          )}
        </div>
        <div className="card">
          <h2 className="card-title">Останні переміщення</h2>
          {recentMovements.length === 0 ? (
            <EmptyState title="Переміщень ще немає" hint="Зареєструйте перше переміщення на сторінці «Рух майна»" />
          ) : (
            recentMovements.map((m) => (
              <div className="wear-list-item" key={m.id}>
                <span>{m.from_location} → {m.to_location}</span>
                <span style={{ color: 'var(--text-muted)', fontSize: 12 }}>{m.movement_date}</span>
              </div>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
