import { useState } from 'react';
import { useAuth } from '../context/AuthContext';
import { authApi } from '../services/api';
import { errorMessage } from '../utils/format';

export default function LoginPage() {
  const { login } = useAuth();
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError('');
    try {
      const res = await authApi.login(username, password);
      login(res.data.access_token);
    } catch (err) {
      setError(errorMessage(err) === 'Сталася помилка' ? "Невірне ім'я користувача або пароль" : errorMessage(err));
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="login-page">
      <div className="login-brand">
        <h1>Інформаційна система управління майном підприємства з інтеграцією MCP-сервера</h1>
        <p>Єдиний контур керування активами: облік, переміщення, списання, математична аналітика та доступ для мовних моделей.</p>
        <ul>
          <li>Управління майном, працівниками та підрозділами</li>
          <li>Історія переміщень та списання</li>
          <li>Моделі амортизації та прогнозування зносу</li>
          <li>Статистика, TOPSIS-рейтинг та індекси концентрації</li>
          <li>MCP-сервер для AI-асистентів</li>
        </ul>
      </div>
      <div className="login-side">
        <form className="login-card" onSubmit={handleSubmit}>
          <h2>Вхід до системи</h2>
          <p className="muted">Введіть облікові дані для продовження</p>
          <label className="field">
            <span className="field-label">Ім'я користувача</span>
            <input
              type="text"
              value={username}
              onChange={(e) => setUsername(e.target.value)}
              placeholder="admin"
              autoComplete="username"
              required
            />
          </label>
          <label className="field">
            <span className="field-label">Пароль</span>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              placeholder="••••••••"
              autoComplete="current-password"
              required
            />
          </label>
          {error && <p className="error-msg">{error}</p>}
          <button type="submit" className="btn btn-primary" disabled={loading}>
            {loading ? 'Вхід…' : 'Увійти'}
          </button>
          <div className="login-hint">Демо-доступ: логін <b>admin</b>, пароль <b>admin123</b></div>
        </form>
      </div>
    </div>
  );
}
