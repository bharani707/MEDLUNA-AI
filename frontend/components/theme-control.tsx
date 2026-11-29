'use client';
import { useEffect, useState } from 'react';
type Theme = 'system' | 'light' | 'dark';
export function ThemeControl(){
 const [theme,setTheme]=useState<Theme>('system');
 useEffect(()=>{try{const saved=localStorage.getItem('medluna-theme');if(saved==='light'||saved==='dark'||saved==='system'){setTheme(saved);document.documentElement.dataset.theme=saved;}}catch{}},[]);
 function change(value:Theme){setTheme(value);document.documentElement.dataset.theme=value;try{localStorage.setItem('medluna-theme',value);}catch{}}
 return <label className="flex items-center gap-2 text-sm">Theme<select className="rounded-lg border border-line bg-panel px-3 py-2 text-foreground" value={theme} onChange={e=>change(e.target.value as Theme)}><option value="system">System</option><option value="light">Light</option><option value="dark">Dark</option></select></label>
}
