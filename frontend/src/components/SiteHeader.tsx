import { useEffect, useLayoutEffect, useRef, useState } from "react";
import { Link, NavLink, useLocation } from "react-router-dom";
import logo from "../assets/logo-gold.svg";
import { MATLA_BEATS } from "../lib/matla";
import { Nuqta } from "./Nuqta";
import "./header.css";

const LEFT = [
  { to: "/ghalib", label: "Ghalib" },
  { to: "/poets", label: "Poets" },
  { to: "/bahr", label: "Bahr atlas" },
];
const RIGHT = [
  { to: "/analysis", label: "Analysis" },
  { to: "/learn", label: "Learn" },
];

// the file's artboard has wide margins; show the untouched mark edge to edge
const LOGO = `${logo}#svgView(viewBox(165,85,655,775))`;

/** How many beats of the line the reader has scrolled through. */
function useScrollBeats(total: number) {
  const [lit, setLit] = useState(0);
  useEffect(() => {
    let frame = 0;
    const read = () => {
      frame = 0;
      const room = document.documentElement.scrollHeight - window.innerHeight;
      setLit(room > 8 ? Math.round(Math.min(1, Math.max(0, window.scrollY / room)) * total) : 0);
    };
    const queue = () => {
      if (!frame) frame = requestAnimationFrame(read);
    };
    read();
    window.addEventListener("scroll", queue, { passive: true });
    const ro = new ResizeObserver(queue);
    ro.observe(document.documentElement);
    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("scroll", queue);
      ro.disconnect();
    };
  }, [total]);
  return lit;
}

export function SiteHeader() {
  const { pathname } = useLocation();
  const [open, setOpen] = useState(false);
  const nav = useRef<HTMLElement>(null);
  const toggle = useRef<HTMLButtonElement>(null);
  const [mark, setMark] = useState<number | null>(null);
  const lit = useScrollBeats(MATLA_BEATS.length);

  useEffect(() => setOpen(false), [pathname]);

  // the nuqta sits under the page you are on
  useLayoutEffect(() => {
    const el = nav.current;
    if (!el) return;
    const place = () => {
      const a = el.querySelector<HTMLElement>(".sh-link.active");
      setMark(a ? a.offsetLeft + a.offsetWidth / 2 : null);
    };
    place();
    const ro = new ResizeObserver(place);
    ro.observe(el);
    return () => ro.disconnect();
  }, [pathname]);

  useEffect(() => {
    if (!open) return;
    const onKey = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        setOpen(false);
        toggle.current?.focus();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, [open]);

  return (
    <header className={`site-header ${open ? "open" : ""}`}>
      <nav className="sh-in" aria-label="Main" ref={nav}>
        <button ref={toggle} type="button" className="sh-toggle" aria-expanded={open} aria-controls="site-menu" onClick={() => setOpen(!open)}>
          {open ? "Close" : "Menu"}
        </button>
        <div className="sh-side">
          {LEFT.map((l) => (
            <NavLink key={l.to} to={l.to} className="sh-link">
              {l.label}
            </NavLink>
          ))}
        </div>
        <Link to="/" className="sh-logo" aria-label="Aruuz Nigar, home" onClick={() => setOpen(false)}>
          <img src={LOGO} alt="" width="71" height="84" />
        </Link>
        <div className="sh-side end">
          {RIGHT.map((l) => (
            <NavLink key={l.to} to={l.to} className="sh-link">
              {l.label}
            </NavLink>
          ))}
          <NavLink to="/scan" className="sh-button" onClick={() => setOpen(false)}>
            Studio
          </NavLink>
        </div>
        {mark !== null && (
          <span className="sh-mark" style={{ transform: `translateX(${mark}px)` }} aria-hidden="true">
            <Nuqta />
          </span>
        )}
      </nav>
      <div id="site-menu" className="sh-menu">
        <NavLink to="/" end onClick={() => setOpen(false)}>
          Home
        </NavLink>
        {[...LEFT, ...RIGHT].map((l) => (
          <NavLink key={l.to} to={l.to} onClick={() => setOpen(false)}>
            {l.label}
          </NavLink>
        ))}
      </div>
      {/* the page read as one line of verse: a beat lights for each fifteenth of the way down */}
      <div className="sh-beats" aria-hidden="true">
        {MATLA_BEATS.map((b, i) => (
          <i key={i} className={`${b.long ? "L" : "S"} ${b.ends ? "ends" : ""} ${i < lit ? "read" : ""}`} />
        ))}
      </div>
    </header>
  );
}
