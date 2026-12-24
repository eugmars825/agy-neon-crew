import { StrictMode } from "react"; import { createRoot } from "react-dom/client";
import "@fontsource/space-grotesk/500.css"; import "@fontsource/space-grotesk/700.css";
import "@fontsource/dm-sans/400.css"; import "@fontsource/dm-sans/500.css"; import "@fontsource/dm-sans/700.css";
import "@fontsource/ibm-plex-mono/400.css";
import "./styles/tokens.css"; import "./styles/fluent-grid.css"; import "./styles/app.css";
import { App } from "./App";
createRoot(document.getElementById("root")!).render(<StrictMode><App /></StrictMode>);
