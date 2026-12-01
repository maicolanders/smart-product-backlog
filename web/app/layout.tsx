import type { Metadata } from "next";
import { Geist, Lora } from "next/font/google";
import "./globals.css";

const geistSans = Geist({
  variable: "--font-geist-sans",
  subsets: ["latin"],
});

const lora = Lora({
  variable: "--font-lora",
  subsets: ["latin"],
});

export const metadata: Metadata = {
  title: "ReQubo — Ideas que se convierten en software",
  description:
    "ReQubo transforma reuniones con stakeholders en un Smart Product Backlog: historias de usuario generadas, clasificadas, estimadas y priorizadas con IA, validadas por humanos en cada etapa.",
};

// Fija el tema antes del primer pintado (sin parpadeo): preferencia guardada
// o, si no hay, la del sistema. Al imprimir / exportar a PDF usa el claro.
const themeScript = `(function(){try{var t=localStorage.getItem("theme");if(t!=="light"&&t!=="dark")t=matchMedia("(prefers-color-scheme: dark)").matches?"dark":"light";document.documentElement.setAttribute("data-theme",t)}catch(e){}var d=document.documentElement,p;addEventListener("beforeprint",function(){p=d.dataset.theme;d.dataset.theme="light"});addEventListener("afterprint",function(){if(p)d.dataset.theme=p})})()`;

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html
      lang="es"
      data-theme="light"
      suppressHydrationWarning
      className={`${geistSans.variable} ${lora.variable} h-full antialiased`}
    >
      <head>
        <script dangerouslySetInnerHTML={{ __html: themeScript }} />
      </head>
      <body className="min-h-full flex flex-col">{children}</body>
    </html>
  );
}
