import type { Metadata } from 'next';
import './globals.css';
export const metadata: Metadata = { title: 'MEDLUNA-AI', description: 'Medical document intelligence academic prototype' };
export default function Layout({children}:{children:React.ReactNode}){return <html lang="en"><body>{children}</body></html>}
