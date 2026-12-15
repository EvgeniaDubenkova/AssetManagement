import { useLocation } from 'react-router-dom';

const titles: Record<string, string> = {
  '/': 'Панель керування',
  '/assets': 'Майно підприємства',
  '/employees': 'Працівники',
  '/departments': 'Підрозділи',
  '/categories': 'Категорії майна',
  '/movements': 'Рух майна',
  '/disposals': 'Списання майна',
  '/analytics': 'Математична аналітика',
};

export default function Topbar() {
  const { pathname } = useLocation();
  const title = pathname.startsWith('/assets/') ? 'Картка майна' : titles[pathname] || 'Управління майном';
  const today = new Date().toLocaleDateString('uk-UA', {
    weekday: 'long',
    day: 'numeric',
    month: 'long',
    year: 'numeric',
  });

  return (
    <header className="topbar">
      <div className="crumbs">Управління майном / {title}</div>
      <div className="date">{today}</div>
    </header>
  );
}
