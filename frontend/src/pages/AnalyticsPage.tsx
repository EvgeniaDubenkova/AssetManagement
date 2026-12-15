import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import { analyticsApi, assetsApi, depreciationApi } from '../services/api';
import type {
  AnalyticsOverview,
  Asset,
  DepreciationMethod,
  DepreciationSchedule,
  ForecastResult,
  TopsisResult,
} from '../types';
import { EmptyState, Field, PageHeader, Spinner } from '../components/ui';
import { errorMessage, formatMoney, wearColor } from '../utils/format';

function compactMoney(value: number): string {
  if (Math.abs(value) >= 1_000_000) return `${(value / 1_000_000).toFixed(1)}М`;
  if (Math.abs(value) >= 1_000) return `${(value / 1_000).toFixed(0)}к`;
  return value.toFixed(0);
}

function BarChart({ data, format }: { data: Record<string, number>; format?: (v: number) => string }) {
  const entries = Object.entries(data);
  if (!entries.length) return <EmptyState title="Немає даних" />;
  const max = Math.max(...entries.map(([, v]) => v), 1);
  return (
    <div>
      {entries.map(([label, value]) => (
        <div className="chart-bar" key={label}>
          <span className="label" title={label}>{label}</span>
          <div className="bar">
            <div className="bar-fill" style={{ width: `${Math.max((value / max) * 100, 4)}%` }}>
              {format ? format(value) : value.toFixed(0)}
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}

function ForecastChart({ result }: { result: ForecastResult }) {
  const points = result.series;
  if (points.length < 2) return <EmptyState title="Недостатньо точок для графіка" />;
  const values = points.map((p) => p.residual_value);
  const low = Math.min(...values, result.forecast.lower_95);
  const high = Math.max(...values, result.forecast.upper_95);
  const span = high - low || 1;
  const x = (index: number) => 46 + (index / (points.length - 1)) * 530;
  const y = (value: number) => 190 - ((value - low) / span) * 155;
  const line = points.map((p, i) => `${x(i)},${y(p.residual_value)}`).join(' ');
  const band = [
    ...points.map((p, i) => `${x(i)},${y(result.forecast.lower_95)}`),
    ...points.slice().reverse().map((_, i) => `${x(points.length - 1 - i)},${y(result.forecast.upper_95)}`),
  ].join(' ');
  const grid = [0, 1, 2, 3].map((step) => {
    const value = low + (span * step) / 3;
    return { value, py: y(value) };
  });

  return (
    <svg className="forecast-chart" viewBox="0 0 600 220" role="img" aria-label="Графік прогнозу залишкової вартості">
      {grid.map((g) => (
        <g key={g.value}>
          <line x1="46" x2="576" y1={g.py} y2={g.py} stroke="var(--border)" strokeWidth="1" />
          <text x="4" y={g.py + 4} fontSize="10" fill="var(--text-muted)">{compactMoney(g.value)}</text>
        </g>
      ))}
      <polygon points={band} fill="rgba(59, 91, 219, 0.10)" />
      <polyline points={line} fill="none" stroke="var(--primary)" strokeWidth="2.5" strokeLinejoin="round" />
      <circle cx={x(points.length - 1)} cy={y(points[points.length - 1].residual_value)} r="4" fill="var(--primary)" />
      <text x="46" y="211" fontSize="10" fill="var(--text-muted)">0</text>
      <text x="576" y="211" fontSize="10" fill="var(--text-muted)" textAnchor="end">{result.months} міс.</text>
    </svg>
  );
}

function Metric({ label, value, hint }: { label: string; value: string; hint?: string }) {
  return (
    <div className="metric">
      <div className="metric-label">{label}</div>
      <div className="metric-value">{value}</div>
      {hint && <div className="metric-hint">{hint}</div>}
    </div>
  );
}

export default function AnalyticsPage() {
  const [overview, setOverview] = useState<AnalyticsOverview | null>(null);
  const [ranking, setRanking] = useState<TopsisResult | null>(null);
  const [assets, setAssets] = useState<Asset[]>([]);
  const [methods, setMethods] = useState<DepreciationMethod[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const [months, setMonths] = useState(12);
  const [forecastMethod, setForecastMethod] = useState('linear');
  const [forecast, setForecast] = useState<ForecastResult | null>(null);
  const [forecastLoading, setForecastLoading] = useState(false);

  const [assetId, setAssetId] = useState('');
  const [method, setMethod] = useState('linear');
  const [salvage, setSalvage] = useState(0.05);
  const [factor, setFactor] = useState(2);
  const [schedule, setSchedule] = useState<DepreciationSchedule | null>(null);
  const [comparison, setComparison] = useState<DepreciationSchedule[]>([]);
  const [scheduleLoading, setScheduleLoading] = useState(false);

  useEffect(() => {
    Promise.all([
      analyticsApi.overview(),
      analyticsApi.ranking(10),
      assetsApi.getAll(),
      depreciationApi.getMethods(),
    ])
      .then(([o, r, a, m]) => {
        setOverview(o.data);
        setRanking(r.data);
        setAssets(a.data);
        setMethods(m.data);
        if (a.data.length) setAssetId(a.data[0].id);
      })
      .catch((e) => setError(errorMessage(e)))
      .finally(() => setLoading(false));
  }, []);

  useEffect(() => {
    setForecastLoading(true);
    analyticsApi.forecast(months, forecastMethod)
      .then((res) => setForecast(res.data))
      .catch((e) => setError(errorMessage(e)))
      .finally(() => setForecastLoading(false));
  }, [months, forecastMethod]);

  useEffect(() => {
    if (!assetId) return;
    setScheduleLoading(true);
    const params = { salvage_rate: salvage, factor };
    Promise.all([
      depreciationApi.getSchedule(assetId, { ...params, method }),
      depreciationApi.compare(assetId, params),
    ])
      .then(([s, c]) => {
        setSchedule(s.data);
        setComparison(c.data);
      })
      .catch((e) => setError(errorMessage(e)))
      .finally(() => setScheduleLoading(false));
  }, [assetId, method, salvage, factor]);

  if (loading) return <Spinner />;
  if (error && !overview) return <EmptyState title="Не вдалося завантажити аналітику" hint={error} />;
  if (!overview) return <EmptyState title="Немає даних для аналізу" />;

  const d = overview.descriptive;
  const maxScore = Math.max(...(ranking?.ranking.map((r) => r.score) ?? [1]), 0.0001);

  return (
    <div>
      <PageHeader
        title="Математична аналітика"
        desc="Статистичні розподіли, індекси концентрації, багатокритеріальний рейтинг та прогнозування залишкової вартості"
      />

      <div className="stats-grid">
        <div className="stat-card"><h3>Середня вартість</h3><div className="value">{formatMoney(d.mean)}</div><div className="hint">μ · вибіркове середнє</div></div>
        <div className="stat-card cyan"><h3>Медіана</h3><div className="value">{formatMoney(d.median)}</div><div className="hint">Me · 50-й перцентиль</div></div>
        <div className="stat-card orange"><h3>Стандартне відхилення</h3><div className="value">{formatMoney(d.std_dev)}</div><div className="hint">σ · розсіювання вартості</div></div>
        <div className="stat-card green"><h3>Коефіцієнт варіації</h3><div className="value">{d.cv}%</div><div className="hint">σ / μ · відносний розкид</div></div>
        <div className="stat-card"><h3>Індекс Джині</h3><div className="value">{overview.gini}</div><div className="hint">0 — рівність, 1 — монополія</div></div>
        <div className="stat-card cyan"><h3>HHI</h3><div className="value">{overview.hhi_by_department}</div><div className="hint">концентрація за підрозділами</div></div>
      </div>

      <div className="card-grid-2">
        <div className="card">
          <h2 className="card-title">Описовий розподіл вартості</h2>
          <div className="metric-grid">
            <Metric label="Обсяг вибірки" value={String(d.count)} hint="актив на обліку" />
            <Metric label="Дисперсія" value={formatMoney(d.variance)} hint="σ²" />
            <Metric label="Мінімум" value={formatMoney(d.min)} />
            <Metric label="Максимум" value={formatMoney(d.max)} />
            <Metric label="Асиметрія" value={String(d.skewness)} hint="Sk · напрям хвоста" />
            <Metric label="Ексцес" value={String(d.excess_kurtosis)} hint="Ek · гострота хвостів" />
            <Metric label="95% ДІ (нижня)" value={formatMoney(d.ci95_lower)} hint="μ − 1,96·σ/√n" />
            <Metric label="95% ДІ (верхня)" value={formatMoney(d.ci95_upper)} hint="μ + 1,96·σ/√n" />
          </div>
          <p className="formula-note">
            Формати: Sk = m₃/m₂^1,5 · Ek = m₄/m₂² − 3 · ДІ = μ ± 1,96·σ/√n
          </p>
        </div>
        <div className="card">
          <h2 className="card-title">Концентрація та ефект Парето</h2>
          <p className="math-lead">
            {overview.pareto.assets_count} активів ({overview.pareto.assets_percent}%) формують{' '}
            <strong>{overview.pareto.value_percent}%</strong> сумарної вартості при порозі {overview.pareto.threshold_percent}%.
          </p>
          <div className="gauge">
            <div className="gauge-label">Частка вартості</div>
            <div className="gauge-track"><div className="gauge-fill" style={{ width: `${Math.min(overview.pareto.value_percent, 100)}%` }} /></div>
            <div className="gauge-label">Частка активів</div>
            <div className="gauge-track"><div className="gauge-fill secondary" style={{ width: `${Math.min(overview.pareto.assets_percent, 100)}%` }} /></div>
          </div>
          <div className="mt">
            <h3 className="sub-title">Найвартісніші об'єкти</h3>
            {overview.pareto.top.map((item) => (
              <div className="wear-list-item" key={item.label}>
                <span title={item.label}>{item.label}</span>
                <span className="muted">{item.share_percent}% · {formatMoney(item.value)}</span>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className="card">
        <h2 className="card-title">Вартість майна за підрозділами</h2>
        <BarChart data={overview.by_department_value} format={(v) => formatMoney(v)} />
      </div>

      <div className="card">
        <div className="table-toolbar">
          <div>
            <h2 className="card-title">Багатокритеріальний рейтинг (TOPSIS)</h2>
            <p className="math-lead">{ranking?.method || 'TOPSIS'} · ваги визначено ентропійним методом</p>
          </div>
          <Link className="link" to="/assets">Усі активи →</Link>
        </div>
        <div className="weight-row">
          {ranking?.criteria.map((c) => (
            <span className="weight-chip" key={c.key}>
              {c.label} <strong>{c.weight}</strong> <small>({c.direction === 'benefit' ? 'максимум' : 'мінімум'})</small>
            </span>
          ))}
        </div>
        <div className="table-container">
          <table>
            <thead><tr>
              <th>#</th><th>Майно</th><th>Підрозділ</th><th className="num">Знос, %</th>
              <th className="num">Залишкова частка</th><th>Оцінка C*</th>
            </tr></thead>
            <tbody>
              {(ranking?.ranking || []).map((row) => (
                <tr key={row.id}>
                  <td>{row.rank}</td>
                  <td><Link className="link" to={`/assets/${row.id}`}>{row.name}</Link></td>
                  <td>{row.department}</td>
                  <td className="num" style={{ color: wearColor(row.wear) }}>{row.wear}%</td>
                  <td className="num">{(row.residual_ratio * 100).toFixed(1)}%</td>
                  <td>
                    <div className="score-cell">
                      <span className="score-value">{row.score}</span>
                      <div className="score-track"><div className="score-fill" style={{ width: `${(row.score / maxScore) * 100}%` }} /></div>
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
        <p className="formula-note">
          C* = D⁻ / (D⁺ + D⁻), де D⁺ та D⁻ — евклідові відстані до ідеального та антиідеального рішення;
          ваги критеріїв wⱼ = (1 − Eⱼ) / Σ(1 − Eⱼ), Eⱼ = −Σpᵢⱼ·ln(pᵢⱼ)/ln(n).
        </p>
      </div>

      <div className="card">
        <h2 className="card-title">Прогноз залишкової вартості</h2>
        <div className="control-row">
          <Field label="Горизонт, міс.">
            <select value={months} onChange={(e) => setMonths(Number(e.target.value))}>
              {[6, 12, 24, 36].map((m) => <option key={m} value={m}>{m}</option>)}
            </select>
          </Field>
          <Field label="Модель зносу">
            <select value={forecastMethod} onChange={(e) => setForecastMethod(e.target.value)}>
              {methods.map((m) => <option key={m.key} value={m.key}>{m.label}</option>)}
            </select>
          </Field>
        </div>
        {forecastLoading || !forecast ? <Spinner /> : (
          <>
            <div className="metric-grid">
              <Metric label="Поточна вартість" value={formatMoney(forecast.current_value)} />
              <Metric label={`Прогноз через ${forecast.months} міс.`} value={formatMoney(forecast.forecast.residual_value)} />
              <Metric label="95% довірчий інтервал" value={`${formatMoney(forecast.forecast.lower_95)} … ${formatMoney(forecast.forecast.upper_95)}`} />
              <Metric label="Нахил тренду" value={`${formatMoney(forecast.trend.monthly_slope)}/міс`} />
              <Metric label="R²" value={String(forecast.trend.r_squared)} hint="якість апроксимації" />
              <Metric label="σ залишків" value={formatMoney(forecast.trend.residual_std_dev)} />
            </div>
            <ForecastChart result={forecast} />
            <p className="formula-note">
              ŷ = a + b·t, b = Σ(x−x̄)(y−ȳ)/Σ(x−x̄)², R² = 1 − SSE/SST;
              передбачний інтервал: ŷ ± 1,96·σ·√(1 + 1/n + (t−x̄)²/Σ(x−x̄)²).
            </p>
          </>
        )}
      </div>

      <div className="card">
        <h2 className="card-title">Моделі амортизації окремого активу</h2>
        <div className="control-row">
          <Field label="Актив">
            <select value={assetId} onChange={(e) => setAssetId(e.target.value)}>
              {assets.map((a) => <option key={a.id} value={a.id}>{a.inventory_number} · {a.name}</option>)}
            </select>
          </Field>
          <Field label="Модель">
            <select value={method} onChange={(e) => setMethod(e.target.value)}>
              {methods.map((m) => <option key={m.key} value={m.key}>{m.label}</option>)}
            </select>
          </Field>
          <Field label="Ліквідаційна вартість">
            <select value={salvage} onChange={(e) => setSalvage(Number(e.target.value))}>
              {[0, 0.05, 0.1, 0.2].map((s) => <option key={s} value={s}>{s * 100}%</option>)}
            </select>
          </Field>
          <Field label="Коефіцієнт прискорення">
            <select value={factor} onChange={(e) => setFactor(Number(e.target.value))}>
              {[1, 1.5, 2, 3].map((f) => <option key={f} value={f}>{f}</option>)}
            </select>
          </Field>
        </div>
        {scheduleLoading || !schedule ? <Spinner /> : (
          <>
            <div className="metric-grid">
              <Metric label="Термін служби" value={`${schedule.useful_life} років`} />
              <Metric label="Вже використано" value={`${schedule.years_in_use} років`} />
              <Metric label="Списано" value={formatMoney(schedule.depreciated_amount)} hint={`${schedule.depreciation_percent}%`} />
              <Metric label="Залишкова вартість" value={formatMoney(schedule.residual_value)} />
              <Metric label="Ліквідаційна вартість" value={formatMoney(schedule.salvage_value)} />
              <Metric label="Річна норма" value={`${schedule.annual_rate}%`} />
            </div>
            <p className="formula-note">Обрана модель: {schedule.method_label} · {schedule.formula}</p>
            <h3 className="sub-title">Порівняння моделей</h3>
            <div className="table-container">
              <table>
                <thead><tr>
                  <th>Модель</th><th className="num">Термін, років</th><th className="num">Списано</th>
                  <th className="num">Залишкова вартість</th><th className="num">Знос</th>
                </tr></thead>
                <tbody>
                  {comparison.map((c) => (
                    <tr key={c.method}>
                      <td>{c.method_label}</td>
                      <td className="num">{c.useful_life}</td>
                      <td className="num">{formatMoney(c.depreciated_amount)}</td>
                      <td className="num">{formatMoney(c.residual_value)}</td>
                      <td className="num">{c.depreciation_percent}%</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <h3 className="sub-title">Річний графік списання</h3>
            <div className="table-container">
              <table>
                <thead><tr>
                  <th>Рік</th><th className="num">Початкова вартість</th><th className="num">Списання</th><th className="num">Кінцева вартість</th>
                </tr></thead>
                <tbody>
                  {schedule.schedule.map((row) => (
                    <tr key={row.year}>
                      <td>{row.year}</td>
                      <td className="num">{formatMoney(row.opening_value)}</td>
                      <td className="num">{formatMoney(row.expense)}</td>
                      <td className="num">{formatMoney(row.closing_value)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </>
        )}
      </div>
    </div>
  );
}
