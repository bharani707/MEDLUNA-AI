import { cookies } from 'next/headers';
export const backend='http://127.0.0.1:8000';
export const cookieName='medluna_session';
export const cookieOptions={httpOnly:true,sameSite:'strict' as const,path:'/',secure:process.env.MEDLUNA_HTTPS==='1',maxAge:900};
export function sameOrigin(req:Request){return req.headers.get('origin')===(process.env.MEDLUNA_ORIGIN||'http://127.0.0.1:3000');}
export function reply(data:unknown,status=200){return Response.json(data,{status,headers:{'Cache-Control':'no-store'}});}
export async function token(){return (await cookies()).get(cookieName)?.value;}
