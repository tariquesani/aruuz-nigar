import { StrictMode, Suspense, lazy } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Route, Routes } from "react-router-dom";
import "./styles.css";
import { Layout } from "./Layout";
import { Loading } from "./components/ui";
import Home from "./pages/Home";
import Scan from "./pages/Scan";
import Divan from "./pages/Divan";
import Ghazal from "./pages/Ghazal";
import Atlas from "./pages/Atlas";
import MeterPage from "./pages/Meter";

// Flask serves the built app at /studio; the Vite dev server serves it at its base path.
const ROUTER_BASE = import.meta.env.DEV ? "/static/studio" : "/studio";

// The analysis page carries the force-layout code; load it only when opened.
const Analysis = lazy(() => import("./pages/Analysis"));
const Learn = lazy(() => import("./pages/Learn"));
import Poets from "./pages/Poets";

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
              <Suspense fallback={<Loading label="Loading the analysis tools" />}>
                <Analysis />
              </Suspense>
            }
          />
          <Route
            path="learn"
            element={
              <Suspense fallback={<Loading label="Loading the lessons" />}>
                <Learn />
              </Suspense>
            }
          />
          <Route path="*" element={<p>Page not found.</p>} />
        </Route>
      </Routes>
    </BrowserRouter>
  </StrictMode>,
);
