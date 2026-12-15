import { NavLink } from 'react-router-dom';
import { useAuth } from '../context/AuthContext';

const links = [
  { to: '/', label: 'Dashboard', icon: '▦', end: true },
  { to: '/assets', label: 'Майно', icon: '▤', end: false },
  { to: '/employees', label: 'Працівники', icon: '⛉', end: false },
  { to: '/departments', label: 'Підрозділи', icon: '▣', end: false },
  { to: '/categories', label: 'Категорії', icon: '▦', end: false },
  { to: '/movements', label: 'Рух майна', icon: '⇄', end: false },
  { to: '/disposals', label: 'Списання', icon: '✕', end: false },
  { to: '/analytics', label: 'Аналітика', icon: '∑', end: false },
];

export default function Sidebar() {
  const { user, logout } = useAuth();
  const initial = (user?.full_name || user?.username || '?').trim().charAt(0).toUpperCase();

  return (
    <aside className="sidebar">
      <div className="sidebar-brand">
        <div className="logo">Управління майном</div>
        <div className="sub">Інформаційна система + MCP</div>
      </div>
      <nav className="sidebar-nav">
        {links.map((l) => (
          <NavLink key={l.to} to={l.to} end={l.end} className={({ isActive }) => `nav-link${isActive ? ' active' : ''}`}>
            <span className="nav-icon">{l.icon}</span>
            <span className="nav-text">{l.label}</span>
          </NavLink>
        ))}
      </nav>
      <div className="sidebar-user">
        <div className="avatar">{initial}</div>
        <div className="who">
          <div className="name">{user?.full_name || user?.username}</div>
          <div className="role">{user?.role === 'ADMIN' ? 'Адміністратор' : 'Користувач'}</div>
        </div>
        <button className="logout-btn" onClick={logout} title="Вийти">Вийти</button>
      </div>
    </aside>
  );
}
