'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';

const NAV_ITEMS = [
  { label: 'Home', href: '/' },
  { label: 'Impact', href: '/impact' },
  { label: 'Solutions', href: '/solutions' },
  { label: 'About', href: '/about' },
  { label: 'Resources', href: '/resources' }
];

export default function Header() {
  const pathname = usePathname();

  const resolveActive = (href: string) => {
    if (!pathname) {
      return false;
    }

    if (href === '/') {
      return pathname === '/';
    }

    return pathname.startsWith(href);
  };

  return (
    <header className="site-header">
      <div className="header-inner">
        <Link href="/" className="brand">
          Aperture Labs
        </Link>
        <nav aria-label="Main navigation">
          <ul className="nav-links" role="list">
            {NAV_ITEMS.map((item) => (
              <li key={item.href}>
                <Link
                  href={item.href}
                  className={`nav-link${resolveActive(item.href) ? ' active' : ''}`}
                  aria-current={resolveActive(item.href) ? 'page' : undefined}
                >
                  {item.label}
                </Link>
              </li>
            ))}
          </ul>
        </nav>
      </div>
    </header>
  );
}
