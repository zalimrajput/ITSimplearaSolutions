import type { Metadata } from "next";
import SiteNav from "./components/site-nav";
import "./globals.css";

export const metadata: Metadata = {
  title: "Forge Energy | Steel Industry Intelligence",
  description:
    "Explore steel production energy patterns and predict consumption with a trained machine-learning pipeline.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="en">
      <body>
        <SiteNav />
        {children}
        <footer className="site-footer">
          <span>FORGE ENERGY INTELLIGENCE</span>
          <span>Steel industry energy consumption · Model workspace</span>
        </footer>
      </body>
    </html>
  );
}
