import { cookies } from 'next/headers';
import { backend,cookieName,cookieOptions,sameOrigin,reply } from '../../../../lib/session';
export async function POST(req:Request){
 if(!sameOrigin(req))return reply({error:'Forbidden'},403);
 if(!req.headers.get('content-type')?.startsWith('application/x-www-form-urlencoded'))return reply({error:'Invalid request'},415);
 try{
 const reader=req.body?.getReader();if(!reader)return reply({error:'Invalid request'},400);
 let size=0;const decoder=new TextDecoder();let raw='';
 while(true){const {done,value}=await reader.read();if(done)break;size+=value.length;if(size>4096){await reader.cancel();return reply({error:'Too large'},413);}raw+=decoder.decode(value,{stream:true});}
 raw+=decoder.decode();const fields=new URLSearchParams(raw);const username=fields.get('username')||'',password=fields.get('password')||'';
 if(!/^[a-zA-Z0-9]{3,64}$/.test(username)||!password||password.length>512)return reply({error:'Invalid credentials'},400);
 const res=await fetch(backend+'/v1/auth/login',{method:'POST',body:new URLSearchParams({username,password}),cache:'no-store',redirect:'error',signal:AbortSignal.timeout(10000)});
 if(!res.ok)return reply({error:'Login unsuccessful'},res.status===401?401:res.status===429?429:503);
 const data=await res.json();if(typeof data.access_token!=='string'||data.access_token.length>3500||!/^[-_\w]+\.[-_\w]+\.[-_\w]+$/.test(data.access_token))return reply({error:'Invalid session'},502);
 (await cookies()).set(cookieName,data.access_token,cookieOptions);return reply({authenticated:true});
 }catch{return reply({error:'Authentication unavailable'},503);}
}
