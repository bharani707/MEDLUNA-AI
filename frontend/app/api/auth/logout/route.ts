import { cookies } from 'next/headers';
import {cookieName,cookieOptions,sameOrigin,reply} from '../../../../lib/session';
export async function POST(req:Request){if(!sameOrigin(req))return reply({error:'Forbidden'},403);(await cookies()).set(cookieName,'',{...cookieOptions,maxAge:0});return reply({authenticated:false});}
