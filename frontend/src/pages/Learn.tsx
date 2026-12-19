import { useEffect, useRef, useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";

/**
 * Learn: lessons, practice, Khalil's circles, the rukn lab and reference
 * tables. The lab is a self-contained page (public/learn-lab.html, served
 * beside the studio's assets); this page frames it at its full height and
 * keeps its section (#learn-3, #practice, ...) in the studio's URL.
 */
const LAB_SRC = `${import.meta.env.BASE_URL}learn-lab.html`;

export default function Learn() {
  const frame = useRef<HTMLIFrameElement>(null);
  const { hash } = useLocation();
  const navigate = useNavigate();
  const [height, setHeight] = useState(900);
  // the hash the frame opened with; later changes come from inside the frame
  const [initial] = useState(() => hash || "#learn");

  // size the frame to its content, whatever the lab shows
  useEffect(() => {
    const el = frame.current;
    if (!el) return;
    let ro: ResizeObserver | null = null;
    const fit = () => {
      const doc = el.contentDocument;
      // the body, not the document: the document is never shorter than the
      // frame, so measuring it would let the frame grow but never shrink
      if (doc?.body) setHeight(Math.ceil(doc.body.getBoundingClientRect().height) + 24);
    };
    const onLoad = () => {
      const doc = el.contentDocument;
      if (!doc) return;
      fit();
      ro = new ResizeObserver(fit);
      ro.observe(doc.body);
    };
    el.addEventListener("load", onLoad);
    if (el.contentDocument?.readyState === "complete") onLoad();
    return () => {
      el.removeEventListener("load", onLoad);
      ro?.disconnect();
    };
  }, []);

  // a link elsewhere in the studio to another section (/learn#circles): show it in the lab
  useEffect(() => {
    const win = frame.current?.contentWindow;
    if (!win || !hash) return;
    try {
      if (win.location.hash !== hash) win.location.hash = hash;
    } catch {
      /* not loaded yet: the frame opens at `initial` */
    }
  }, [hash]);

  // the lab reports its route: mirror it in the URL and bring its top into view
  useEffect(() => {
    const onMessage = (e: MessageEvent) => {
      if (e.origin !== window.location.origin || e.source !== frame.current?.contentWindow) return;
      const data = e.data as { aruuzLab?: string; hash?: string; to?: string };
      // a bahr link inside the lab: open that studio page
      if (data?.aruuzLab === "navigate" && typeof data.to === "string" && data.to.startsWith("/")) {
        navigate(data.to);
        window.scrollTo(0, 0);
        return;
      }
      if (data?.aruuzLab !== "route" || !data.hash) return;
      if (data.hash !== window.location.hash) navigate({ hash: data.hash }, { replace: true });
      const top = frame.current?.getBoundingClientRect().top ?? 0;
      if (top < 0) frame.current?.scrollIntoView({ block: "start" });
    };
    window.addEventListener("message", onMessage);
    return () => window.removeEventListener("message", onMessage);
  }, [navigate]);

  return (
    <div className="fade-in">
      <div className="spread" style={{ alignItems: "flex-end", flexWrap: "wrap", gap: "0.6rem" }}>
        <div>
          <h1>Learn ʿarūż</h1>
          <p className="muted" style={{ maxWidth: 720, margin: 0 }}>
            Ten short lessons with questions, endless practice, Khalil's five circles, a lab to apply zihāfs and
            ʿilal letter by letter, and reference tables. Lessons 9 and 10 cover the rules the Scan page applies: noon
            ghunna, izafat, flexible endings, taskīn-e-ausat and takhnīq. Bahr names link to the atlas.
          </p>
        </div>
        <div className="row small">
          <Link to="/scan">Scan a line →</Link>
          <Link to="/analysis?tab=zihaf">Zihāfs on real meters →</Link>
        </div>
      </div>
      <iframe
        ref={frame}
        className="learn-frame"
        src={`${LAB_SRC}${initial}`}
        title="Aruuz lessons, practice, circles, rukn lab and tables"
        style={{ height }}
      />
    </div>
  );
}
