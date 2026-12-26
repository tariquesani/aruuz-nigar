import { flushSync } from "react-dom";
import { useCallback, useEffect, useLayoutEffect, useRef, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";
import "./divan-page.css";
import "./learn.css";

/**
 * Learn: lessons, practice, Khalil's circles, the rukn lab and reference tables. The lab is a
 * self-contained page (public/learn-lab.html, served beside the studio's assets); this page frames it at
 * its full height, gives it its sections, and keeps the open one (#learn-3, #practice, ...) in the URL.
 * The frame never scrolls, so the list of lessons, which has to stay in place, is drawn here from what the
 * lab reports: titles, parts, and the progress it saves.
 */
const LAB_SRC = `${import.meta.env.BASE_URL}learn-lab.html`;
const SECTIONS = [
  { hash: "#learn", label: "Lessons" },
  { hash: "#practice", label: "Practice" },
  { hash: "#circles", label: "Circles" },
  { hash: "#lab", label: "Rukn lab" },
  { hash: "#tables", label: "Tables" },
];

interface Course {
  titles: string[];
  /** the lesson open in the lab, from 1 */
  at: number;
  done: number[];
  /** where the reader left off on an earlier visit */
  stop: number | null;
  /** the open lesson's own headings */
  parts: string[];
}

const headerHeight = () => document.querySelector<HTMLElement>(".site-header")?.offsetHeight ?? 0;

export default function Learn() {
  const frame = useRef<HTMLIFrameElement>(null);
  const nav = useRef<HTMLElement>(null);
  const { hash } = useLocation();
  const navigate = useNavigate();
  const [course, setCourse] = useState<Course | null>(null);
  /** the lesson to go on with, fixed when the page opens */
  const [resume, setResume] = useState<number | null>(null);
  const [part, setPart] = useState(-1);
  const [listOpen, setListOpen] = useState(false);
  const body = useRef<HTMLDivElement>(null);
  const bar = useRef<HTMLDivElement>(null);
  const signs = useRef<HTMLDialogElement>(null);
  const [key, setKey] = useState("");
  const want = hash || "#learn";
  const section = SECTIONS.find((s) => s.hash === want.replace(/-\d+$/, ""))?.hash ?? "#learn";
  // unknown until the lab has drawn itself: the frame stays unseen rather than showing at a wrong height
  const [height, setHeight] = useState<number | null>(null);
  const latest = useRef(want);
  latest.current = want;

  /** set once the lab has loaded: draws the frame at its content's height, from then on */
  const reveal = useRef<(() => void) | null>(null);

  /** true if the lab has to turn to another section, which it reports when done */
  const show = useCallback((h: string, first = false) => {
    const win = frame.current?.contentWindow;
    if (!win || (win.location.hash || "#learn") === h) return false;
    // the first turn leaves no step in the history; later ones do, so Back goes through the sections
    // (in full: replace() reads a bare hash against this page, not the frame)
    if (first) win.location.replace(new URL(h, win.location.href));
    else win.location.hash = h;
    return true;
  }, []);

  // size the frame to its content, whatever the lab shows
  useEffect(() => {
    const el = frame.current;
    if (!el) return;
    let ro: ResizeObserver | null = null;
    const onLoad = () => {
      const doc = el.contentDocument;
      if (!doc?.getElementById("lesson")) return;
      // the body, not the document: the document is never shorter than the frame, so it could never shrink
      const fit = () => setHeight(Math.ceil(doc.body.getBoundingClientRect().height));
      reveal.current = () => {
        fit();
        ro?.disconnect();
        ro = new ResizeObserver(fit);
        ro.observe(doc.body);
      };
      if (!show(latest.current, true)) reveal.current();
    };
    el.addEventListener("load", onLoad);
    if (el.contentDocument?.readyState === "complete") onLoad();
    return () => {
      el.removeEventListener("load", onLoad);
      ro?.disconnect();
      reveal.current = null;
    };
  }, [show]);

  // a section picked above, or a link elsewhere in the studio (/learn#circles)
  useEffect(() => {
    if (reveal.current) show(want);
  }, [want, show]);

  // the lab reports its route: mirror it in the URL and bring its top into view
  useEffect(() => {
    const onMessage = (e: MessageEvent) => {
      if (e.origin !== window.location.origin || e.source !== frame.current?.contentWindow) return;
      const data = e.data as { aruuzLab?: string; hash?: string; to?: string } & Course;
      if (data?.aruuzLab === "lessons") {
        // drawn at once: the Continue link can change the height of the band, and the scroll below measures it
        flushSync(() => setCourse(data));
        if (!reveal.current && data.stop) setResume(data.stop);
        return;
      }
      // a bahr link inside the lab: open that studio page
      if (data?.aruuzLab === "navigate" && typeof data.to === "string" && data.to.startsWith("/")) {
        navigate(data.to);
        window.scrollTo(0, 0);
        return;
      }
      // its first report comes before it has been told which section to open
      if (data?.aruuzLab !== "route" || !data.hash || !reveal.current) return;
      if (!frame.current?.style.height) reveal.current();
      if (data.hash !== (window.location.hash || "#learn")) navigate({ hash: data.hash }, { replace: true });
      // another lesson: its own top; another section: the row of sections, so that it stays in reach
      const el = /-\d+$/.test(data.hash) ? body.current : nav.current;
      if (!el) return;
      const top = Math.round(el.getBoundingClientRect().top + window.scrollY - headerHeight());
      if (window.scrollY > top) window.scrollTo(0, top);
    };
    window.addEventListener("message", onMessage);
    return () => window.removeEventListener("message", onMessage);
  }, [navigate]);

  const lessons = section === "#learn" ? course : null;

  /** the headings of the open lesson, inside the frame, and where each stands in this window */
  const heads = () => {
    const el = frame.current;
    const y = el?.getBoundingClientRect().top ?? 0;
    return [...(el?.contentDocument?.querySelectorAll("[data-part]") ?? [])].map((h) => y + h.getBoundingClientRect().top);
  };
  const covered = () => headerHeight() + (bar.current?.offsetHeight ?? 0);
  const goTo = (i: number) => {
    const calm = matchMedia("(prefers-reduced-motion: reduce)").matches;
    window.scrollTo({ top: window.scrollY + heads()[i] - covered() - 28, behavior: calm ? "auto" : "smooth" });
    setListOpen(false);
  };

  // mark the part being read
  useEffect(() => {
    if (!lessons) return;
    let id = 0;
    const read = () => {
      id = 0;
      const line = covered() + (window.innerHeight - covered()) * 0.35;
      setPart(heads().filter((y) => y <= line).length - 1);
    };
    const on = () => {
      id ||= requestAnimationFrame(read);
    };
    on();
    window.addEventListener("scroll", on, { passive: true });
    window.addEventListener("resize", on);
    return () => {
      cancelAnimationFrame(id);
      window.removeEventListener("scroll", on);
      window.removeEventListener("resize", on);
    };
  }, [lessons, height]);

  // the list on small screens closes on Escape, on a press elsewhere (the frame included) and on a new lesson
  useEffect(() => setListOpen(false), [want]);
  useEffect(() => {
    if (!listOpen) return;
    const doc = frame.current?.contentDocument;
    const press = (e: Event) => {
      if (!bar.current?.contains(e.target as Node)) setListOpen(false);
    };
    const esc = (e: KeyboardEvent) => {
      if (e.key !== "Escape") return;
      setListOpen(false);
      bar.current?.querySelector("button")?.focus();
    };
    document.addEventListener("pointerdown", press);
    doc?.addEventListener("pointerdown", press);
    document.addEventListener("keydown", esc);
    return () => {
      document.removeEventListener("pointerdown", press);
      doc?.removeEventListener("pointerdown", press);
      document.removeEventListener("keydown", esc);
    };
  }, [listOpen]);

  const openSigns = () => {
    setKey(frame.current?.contentDocument?.querySelector(".notation ul")?.innerHTML ?? "");
    setListOpen(false);
    signs.current?.showModal();
  };

  const progress = lessons && `${lessons.done.length} of ${lessons.titles.length} done`;
  const list = lessons && (
    <>
      <ol className="le-list">
        {lessons.titles.map((title, i) => {
          const n = i + 1;
          const here = n === lessons.at;
          const done = lessons.done.includes(n);
          return (
            <li key={n}>
              <Link to={`#learn-${n}`} replace aria-current={here ? "step" : undefined}>
                <span className="n">{n}</span>
                <span>{title}</span>
                {done && (
                  <span className="tick">
                    <svg viewBox="0 0 12 10" aria-hidden="true">
                      <path d="m1 5.2 3.4 3.4L11 1.4" />
                    </svg>
                    <span className="sr-only">done</span>
                  </span>
                )}
              </Link>
              {here && lessons.parts.length > 0 && (
                <ol>
                  {lessons.parts.map((p, j) => (
                    <li key={p}>
                      <button aria-current={j === part ? "location" : undefined} onClick={() => goTo(j)}>
                        {p}
                      </button>
                    </li>
                  ))}
                </ol>
              )}
            </li>
          );
        })}
      </ol>
      <p className="le-under">
        <span>{progress}</span>
        <button onClick={openSigns}>What the signs mean</button>
      </p>
    </>
  );

  // on phones the sections slide sideways: keep the open one in view
  useLayoutEffect(() => {
    const el = nav.current;
    const a = el?.querySelector<HTMLElement>("[aria-current]");
    if (el && a) el.scrollTo({ left: a.offsetLeft - (el.clientWidth - a.offsetWidth) / 2 });
  }, [section]);

  return (
    <>
      <section className="bk-top" aria-labelledby="le-title">
        <div className="bk-in le-top">
          <div className="le-head">
            <div>
              <h1 id="le-title">Learn</h1>
              <p>How Urdu verse is measured, from single letters to a whole line of Ghalib.</p>
            </div>
            <p>
              {lessons && resume && resume !== lessons.at && (
                <Link className="le-go" to={`#learn-${resume}`} replace>
                  Continue: {lessons.titles[resume - 1]}
                </Link>
              )}
              <Link to="/scan">Scan a line</Link>
              <Link to="/analysis?tab=zihaf">Zihafs on real meters</Link>
            </p>
          </div>
          <nav className="le-nav" aria-label="Learn" ref={nav}>
            {SECTIONS.map((s) => (
              <Link key={s.hash} to={s.hash} replace aria-current={s.hash === section ? "true" : undefined}>
                {s.label}
              </Link>
            ))}
          </nav>
        </div>
      </section>
      <div className={`le-body ${section === "#learn" ? "le-course" : ""}`} ref={body}>
        <nav className="le-side" aria-label="Lessons">
          {list}
        </nav>
        <div className="le-bar" ref={bar}>
          {lessons && (
            <>
              <button aria-expanded={listOpen} aria-controls="le-drop" onClick={() => setListOpen((o) => !o)}>
                <span className="n">{lessons.at}</span>
                <span className="t">{lessons.titles[lessons.at - 1]}</span>
                <small>{progress}</small>
                <svg viewBox="0 0 12 8" aria-hidden="true">
                  <path d="m1.5 1.5 4.5 4.5 4.5-4.5" />
                </svg>
              </button>
              <nav id="le-drop" aria-label="Lessons" hidden={!listOpen}>
                {list}
              </nav>
            </>
          )}
        </div>
        <iframe
          ref={frame}
          className="le-frame"
          src={LAB_SRC}
          title="Lessons, practice, circles, rukn lab and tables"
          style={height === null ? { visibility: "hidden" } : { height }}
        />
      </div>
      <dialog className="le-signs" ref={signs} aria-labelledby="le-signs-title" onClick={(e) => e.target === e.currentTarget && e.currentTarget.close()}>
        <div>
          <h2 id="le-signs-title">What the signs mean</h2>
          {/* the lab's own key, from the page this one frames */}
          <ul dangerouslySetInnerHTML={{ __html: key }} />
          <button onClick={() => signs.current?.close()}>Close</button>
        </div>
      </dialog>
    </>
  );
}
