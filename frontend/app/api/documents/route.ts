import {backend,token,reply,sameOrigin} from '../../../lib/session';
export const dynamic='force-dynamic';
export async function GET(){const jwt=await token();if(!jwt)return reply({error:'Unauthorized'},401);try{const res=await fetch(backend+'/v1/documents?limit=100',{headers:{Authorization:'Bearer '+jwt},cache:'no-store',redirect:'error',signal:AbortSignal.timeout(10000)});if(!res.ok)return reply({error:'Request rejected'},[401,403,429].includes(res.status)?res.status:503);return reply(await res.json());}catch{return reply({error:'Backend unavailable'},503);}}

export async function POST(req:Request){
 if(!sameOrigin(req))return reply({error:'Forbidden'},403);
 const jwt=await token();if(!jwt)return reply({error:'Unauthorized'},401);
 const type=req.headers.get('content-type')||'';
 if(!type.startsWith('multipart/form-data;'))return reply({error:'Unsupported request'},415);
 const max=20*1024*1024+65536;
 try{
 const reader=req.body?.getReader();if(!reader)return reply({error:'Missing file'},400);
 const chunks:Uint8Array<ArrayBuffer>[]=[];let size=0;
 while(true){const {done,value}=await reader.read();if(done)break;size+=value.length;if(size>max){await reader.cancel();return reply({error:'Upload too large'},413);}chunks.push(new Uint8Array(value));}
 const form=await new Response(new Blob(chunks),{headers:{'content-type':type}}).formData();
 const file=form.get('file');
 if(form.getAll('file').length!==1||!(file instanceof File)||!file.size||file.size>20*1024*1024||form.get('approved')!=='true')return reply({error:'Valid file and approval required'},400);
 if(!/\.(pdf|png|jpe?g|tiff?|webp)$/i.test(file.name))return reply({error:'Unsupported file'},415);
 const body=new FormData();body.set('file',file,'document.'+file.name.split('.').pop()?.toLowerCase());body.set('approved','true');
 const res=await fetch(backend+'/v1/documents',{method:'POST',headers:{Authorization:'Bearer '+jwt},body,cache:'no-store',redirect:'error',signal:AbortSignal.timeout(120000)});
 if(!res.ok)return reply({error:'Document processing rejected'},[400,401,403,413,415,422,429].includes(res.status)?res.status:503);
 const result=await res.json();return reply({id:result.id,status:result.result?.status,result:result.result});
 }catch{return reply({error:'Upload unavailable or malformed'},503);}
}
