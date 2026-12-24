import { StrictMode, Suspense, lazy, type ReactNode } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Link, Route, Routes } from "react-router-dom";
import "./styles.css";
import { Layout } from "./Layout";
import Home from "./pages/Home";
import Scan from "./pages/Scan";
import Divan from "./pages/Divan";
import Ghazal from "./pages/Ghazal";
import Atlas from "./pages/Atlas";
import "./pages/divan-page.css";
import MeterPage from "./pages/Meter";

// Flask serves the built app at /studio; the Vite dev server serves it at its base path.
const ROUTER_BASE = import.meta.env.DEV ? "/static/studio" : "/studio";

// The analysis page carries the force-layout code; load it only when opened.
const Analysis = lazy(() => import("./pages/Analysis"));
const Learn = lazy(() => import("./pages/Learn"));
import Poets from "./pages/Poets";

const Band = ({ children }: { children: ReactNode }) => (
  <section className="bk-top">
    <div className="bk-in bk-wait">
      <p>{children}</p>
    </div>
  </section>
);

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <BrowserRouter basename={ROUTER_BASE}>
      <Routes>
        <Route element={<Layout />}>
          <Route index element={<Home />} />
          <Route path="scan" element={<Scan />} />
          <Route path="ghalib" element={<Divan />} />
          <Route path="ghalib/:n" element={<Ghazal />} />
          <Route path="poets" element={<Poets />} />
          <Route path="poets/:poet" element={<Divan />} />
          <Route path="poets/:poet/:n" element={<Ghazal />} />
          <Route path="bahr" element={<Atlas />} />
          <Route path="bahr/:id" element={<MeterPage />} />
          <Route
            path="analysis"
            element={
              <Suspense fallback={<Band>Loading the analysis</Band>}>
                <Analysis />
              </Suspense>
            }
          />
          <Route
            path="learn"
            element={
              <Suspense fallback={<Band>Loading the lessons</Band>}>
                <Learn />
              </Suspense>
            }
          />
          <Route path="*" element={<Band>There is no page here. <Link to="/">Go to the home page</Link></Band>} />
        </Route>
      </Routes>
    </BrowserRouter>
  </StrictMode>,
);
