'use client';
import {useState} from 'react';
export function SessionControls(){const [message,setMessage]=useState('');async function logout(){try{const r=await fetch('/api/auth/logout',{method:'POST'});if(r.ok)location.assign('/login');else setMessage('Sign-out failed');}catch{setMessage('Sign-out failed');}}return <div className="flex flex-wrap items-center gap-3"><a href="/login" className="underline">Sign in</a><button type="button" onClick={logout} className="underline">Sign out</button><span role="status">{message}</span></div>}
