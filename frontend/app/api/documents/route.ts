import {backend,token,reply} from '../../../lib/session';
export const dynamic='force-dynamic';
export async function GET(){const jwt=await token();if(!jwt)return reply({error:'Unauthorized'},401);try{const res=await fetch(backend+'/v1/documents?limit=100',{headers:{Authorization:'Bearer '+jwt},cache:'no-store',redirect:'error',signal:AbortSignal.timeout(10000)});if(!res.ok)return reply({error:'Request rejected'},[401,403,429].includes(res.status)?res.status:503);return reply(await res.json());}catch{return reply({error:'Backend unavailable'},503);}}
