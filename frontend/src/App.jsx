import {
  NavLink,
  BrowserRouter,
  Routes,
  Route,
  Navigate,
} from "react-router-dom";
import "./App.css";
import { OverviewPage } from "./pages/OverviewPage";
import { ResearchPage } from "./pages/ResearchPage";
import { ScriptStudioPage } from "./pages/ScriptStudioPage";
import { TranslationStudioPage } from "./pages/TranslationStudioPage";
import { ApprovalCentrePage } from "./pages/ApprovalCentrePage";
import { PublishingPage } from "./pages/PublishingPage";
import { AnalyticsPage } from "./pages/AnalyticsPage";
import { SettingsPage } from "./pages/SettingsPage";
import { ProjectDetailPage } from "./pages/ProjectDetailPage";

export function App() {
  const navLinks = [
    { path: "/overview", label: "Overview", icon: "OV" },
    { path: "/research", label: "Research", icon: "RS" },
    { path: "/script-studio", label: "Script Studio", icon: "SC" },
    { path: "/translation-studio", label: "Translation Studio", icon: "TR" },
    { path: "/approval-centre", label: "Approval Centre", icon: "AP" },
    { path: "/publishing", label: "Publishing", icon: "PB" },
    { path: "/analytics", label: "Analytics", icon: "AN" },
    { path: "/settings", label: "Settings", icon: "ST" },
  ];

  const pageComponents = {
    "/overview": <OverviewPage />,
    "/research": <ResearchPage />,
    "/script-studio": <ScriptStudioPage />,
    "/translation-studio": <TranslationStudioPage />,
    "/approval-centre": <ApprovalCentrePage />,
    "/publishing": <PublishingPage />,
    "/analytics": <AnalyticsPage />,
    "/settings": <SettingsPage />,
    "/project/:id": <ProjectDetailPage />,
  };

  return (
    <BrowserRouter>
      <div className="app-shell">
        <nav>
          <div className="brand">AI Content Factory</div>
          <ul>
            {navLinks.map((link) => (
              <li key={link.path}>
                <NavLink
                  to={link.path}
                  className={({ isActive }) =>
                    isActive ? "nav-link nav-link-active" : "nav-link"
                  }
                >
                  <span className="nav-icon">{link.icon}</span>
                  <span>{link.label}</span>
                </NavLink>
              </li>
            ))}
          </ul>
        </nav>

        <main className="main-content">
          <Routes>
            <Route path="/" element={<Navigate to="/overview" replace />} />
            {Object.entries(pageComponents).map(([path, component]) => (
              <Route key={path} path={path} element={component} />
            ))}
            <Route path="*" element={<Navigate to="/overview" replace />} />
          </Routes>
        </main>
      </div>
    </BrowserRouter>
  );
}