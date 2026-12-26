import { Link } from "react-router-dom";
import logo from "../assets/logo-gold.svg";
import "./closing.css";

const LINKS = [
  { to: "/ghalib", label: "Ghalib" },
  { to: "/poets", label: "Poets" },
  { to: "/bahr", label: "Bahr atlas" },
  { to: "/analysis", label: "Analysis" },
  { to: "/learn", label: "Learn" },
  { to: "/scan", label: "Studio" },
];

export function SiteFooter() {
  return (
    <footer className="site-footer">
      <div className="sf-in">
        <Link to="/" className="sf-logo" aria-label="Aruuz Nigar, home">
          <img src={`${logo}#svgView(viewBox(165,85,655,775))`} alt="" width="54" height="64" />
        </Link>
        <nav aria-label="Footer">
          {LINKS.map((l) => (
            <Link key={l.to} to={l.to}>
              {l.label}
            </Link>
          ))}
        </nav>
        <p>Ghalib's divan comes from Urdu Wikisource (CC BY-SA 4.0). The poetry is in the public domain.</p>
        <a className="sf-classic" href="/">
          Classic app
        </a>
      </div>
    </footer>
  );
}
