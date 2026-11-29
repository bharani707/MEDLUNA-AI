export const dynamic = 'force-dynamic';
export async function GET(){const headers={'Cache-Control':'no-store'};try{const response=await fetch('http://127.0.0.1:8000/health',{cache:'no-store',redirect:'error',signal:AbortSignal.timeout(3000)});return Response.json({available:response.ok},{status:response.ok?200:503,headers});}catch{return Response.json({available:false},{status:503,headers});}}
