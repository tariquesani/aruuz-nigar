import { useEffect } from "react";
import { NavLink, Outlet, useLocation } from "react-router-dom";
import { Urdu } from "./components/ui";

const LINKS = [
  { to: "/", label: "Home", end: true },
  { to: "/scan", label: "Scan" },
  { to: "/ghalib", label: "Ghalib" },
  { to: "/bahr", label: "Bahr atlas" },
  { to: "/poets", label: "Poets" },
  { to: "/analysis", label: "Analysis" },
  { to: "/learn", label: "Learn" },
];

export function Layout() {
  const { pathname } = useLocation();
  // braces matter: newer browsers return a Promise from scrollTo, which React would take for a cleanup
  useEffect(() => {
    window.scrollTo(0, 0);
  }, [pathname]);
  return (
    <div className="shell">
      <header className="topbar">
        <div className="topbar-inner">
          <NavLink to="/" className="brand">
            <Urdu>عروض نگار</Urdu> Studio
          </NavLink>
          <nav className="nav" aria-label="Main">
            {LINKS.map((l) => (
              <NavLink key={l.to} to={l.to} end={l.end} className={({ isActive }) => (isActive ? "active" : "")}>
                {l.label}
              </NavLink>
            ))}
          </nav>
          <a className="classic" href="/">
            Classic app ↗
          </a>
        </div>
      </header>
      <main>
        <Outlet />
      </main>
      <footer className="footer">
        Aruuz Nigar · Ghalib's divan from Urdu Wikisource (CC BY-SA 4.0); the poetry is in the public domain.
      </footer>
    </div>
  );
}
