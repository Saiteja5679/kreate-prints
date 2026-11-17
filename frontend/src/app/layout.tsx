import type { Metadata } from "next";
import "./globals.css";
export const metadata: Metadata = {title:"Kreate Prints | Custom Printing & Merchandise",description:"Visiting cards, custom T-shirts, business printing and promotional merchandise."};
export default function RootLayout({children}:{children:React.ReactNode}) { return <html lang="en"><body>{children}</body></html>; }
